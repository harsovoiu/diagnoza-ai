use std::ffi::{c_void, CStr, CString, OsStr};
use std::os::windows::ffi::OsStrExt;
use std::ptr;
use std::sync::{Arc, Mutex, atomic::{AtomicBool, Ordering}};
use std::collections::VecDeque;
use pyo3::prelude::*;
use pyo3::exceptions::PyRuntimeError;

type HMODULE = *mut c_void;

extern "system" {
    fn LoadLibraryW(lpFileName: *const u16) -> HMODULE;
    fn GetProcAddress(hModule: HMODULE, lpProcName: *const i8) -> *mut c_void;
    fn FreeLibrary(hModule: HMODULE) -> i32;
}

fn load_win32(path: &str) -> Result<HMODULE, String> {
    let wide: Vec<u16> = OsStr::new(path).encode_wide().chain(std::iter::once(0)).collect();
    let h = unsafe { LoadLibraryW(wide.as_ptr()) };
    if h.is_null() { Err(format!("Failed to load {}", path)) } else { Ok(h) }
}

fn get_proc(h: HMODULE, name: &[u8]) -> Result<*mut c_void, String> {
    let c = CString::new(name).map_err(|e| e.to_string())?;
    let p = unsafe { GetProcAddress(h, c.as_ptr()) };
    if p.is_null() { Err(format!("Symbol not found: {}", String::from_utf8_lossy(name))) } else { Ok(p) }
}

unsafe fn load_fn<T>(h: HMODULE, name: &[u8]) -> Result<T, String> {
    let p = get_proc(h, name)?;
    Ok(std::mem::transmute_copy::<*mut c_void, T>(&p))
}

pub const ISO15765: u32 = 5;
pub const FLOW_CONTROL_FILTER: u32 = 0x03;
pub const CLEAR_RX_BUFFER: u32 = 0x08;
pub const CLEAR_MSG_FILTERS: u32 = 0x0A;
pub const READ_VBATT: u32 = 0x03;
pub const SET_CONFIG: u32 = 0x02;

#[repr(C)]
#[derive(Clone, Copy)]
pub struct PassThruMsg {
    protocol_id: u32, rx_status: u32, tx_flags: u32, timestamp: u32,
    data_size: u32, extra_data_index: u32, data: [u8; 4128],
}

impl PassThruMsg {
    pub fn new(pid: u32, d: &[u8]) -> Self {
        let n = d.len().min(4128); let mut s = Self::zeroed();
        s.protocol_id = pid; s.data_size = n as u32; s.data[..n].copy_from_slice(d); s
    }
    pub fn zeroed() -> Self { PassThruMsg { protocol_id: 0, rx_status: 0, tx_flags: 0, timestamp: 0, data_size: 0, extra_data_index: 0, data: [0u8; 4128] } }
    pub fn get_data(&self) -> Vec<u8> { self.data[..self.data_size as usize].to_vec() }
}

#[repr(C)]
pub struct SConfig { pub parameter: u32, pub value: u32 }

#[repr(C)]
pub struct SConfigList { pub num_of_params: u32, pub config_ptr: *mut SConfig }

struct DllHandle(HMODULE);
unsafe impl Send for DllHandle {}
unsafe impl Sync for DllHandle {}
impl Drop for DllHandle { fn drop(&mut self) { unsafe { FreeLibrary(self.0); } } }

struct J2534Functions {
    _h: Option<DllHandle>,
    open: Option<unsafe extern "system" fn(*const c_void, *mut u32) -> i32>,
    close: Option<unsafe extern "system" fn(u32) -> i32>,
    connect: Option<unsafe extern "system" fn(u32, u32, u32, u32, *mut u32) -> i32>,
    disconnect: Option<unsafe extern "system" fn(u32) -> i32>,
    read_msgs: Option<unsafe extern "system" fn(u32, *mut PassThruMsg, *mut u32, u32) -> i32>,
    write_msgs: Option<unsafe extern "system" fn(u32, *const PassThruMsg, *mut u32, u32) -> i32>,
    start_filt: Option<unsafe extern "system" fn(u32, u32, *const PassThruMsg, *const PassThruMsg, *const PassThruMsg, *mut u32) -> i32>,
    stop_filt: Option<unsafe extern "system" fn(u32, u32) -> i32>,
    ioctl: Option<unsafe extern "system" fn(u32, u32, *const c_void, *mut c_void) -> i32>,
    rd_ver: Option<unsafe extern "system" fn(u32, *mut i8, *mut i8, *mut i8) -> i32>,
    last_err: Option<unsafe extern "system" fn(*mut i8) -> i32>,
}

#[derive(Clone)]
pub struct J2534Api {
    fns: Arc<J2534Functions>,
    pub device_id: Option<u32>,
    pub channel_id: Option<u32>,
}

impl J2534Api {
    pub fn new() -> Self { J2534Api { fns: Arc::new(J2534Functions { _h: None, open: None, close: None, connect: None, disconnect: None, read_msgs: None, write_msgs: None, start_filt: None, stop_filt: None, ioctl: None, rd_ver: None, last_err: None }), device_id: None, channel_id: None } }
    pub fn is_loaded(&self) -> bool { self.fns._h.is_some() }

    pub fn load_dll(&mut self, path: &str) -> Result<(), String> {
        let h = load_win32(path)?;
        let (open, close, connect, disconnect, read_msgs, write_msgs, start_filt, stop_filt, ioctl, rd_ver, last_err) = unsafe {
            (load_fn(h, b"PassThruOpen")?, load_fn(h, b"PassThruClose")?, load_fn(h, b"PassThruConnect")?,
             load_fn(h, b"PassThruDisconnect")?, load_fn(h, b"PassThruReadMsgs")?, load_fn(h, b"PassThruWriteMsgs")?,
             load_fn(h, b"PassThruStartMsgFilter")?, load_fn(h, b"PassThruStopMsgFilter")?,
             load_fn(h, b"PassThruIoctl")?, load_fn(h, b"PassThruReadVersion")?, load_fn(h, b"PassThruGetLastError")?)
        };
        let fns = J2534Functions {
            _h: Some(DllHandle(h)), open: Some(open), close: Some(close),
            connect: Some(connect), disconnect: Some(disconnect),
            read_msgs: Some(read_msgs), write_msgs: Some(write_msgs),
            start_filt: Some(start_filt), stop_filt: Some(stop_filt),
            ioctl: Some(ioctl), rd_ver: Some(rd_ver), last_err: Some(last_err),
        };
        self.fns = Arc::new(fns);
        Ok(())
    }

    fn check(&self, rc: i32) -> Result<(), String> {
        if rc == 0 { return Ok(()); }
        let msg = self.fns.last_err.map(|f| -> String {
            let mut b = [0i8; 256];
            if unsafe { f(b.as_mut_ptr()) } == 0 {
                unsafe { CStr::from_ptr(b.as_ptr()) }.to_string_lossy().to_string()
            } else { format!("code={}", rc) }
        }).unwrap_or_else(|| format!("code={}", rc));
        Err(format!("J2534 err {}: {}", rc, msg))
    }

    pub fn open_dev(&mut self, name: Option<&str>) -> Result<u32, String> {
        let f = self.fns.open.ok_or("DLL not loaded")?;
        let p = name.and_then(|n| CString::new(n).ok()).map(|c| c.into_raw() as *const c_void).unwrap_or(ptr::null());
        let mut id: u32 = 0; let rc = unsafe { f(p, &mut id) }; self.check(rc)?;
        self.device_id = Some(id); Ok(id)
    }

    pub fn close_dev(&mut self) -> Result<(), String> {
        let id = self.device_id.ok_or("Not opened")?;
        let rc = unsafe { (self.fns.close.ok_or("DLL not loaded")?)(id) }; self.check(rc)?;
        self.device_id = None; self.channel_id = None; Ok(())
    }

    pub fn connect(&mut self, pid: u32, flags: u32, baud: u32) -> Result<u32, String> {
        let did = self.device_id.ok_or("Device not opened")?;
        let mut ch: u32 = 0;
        let rc = unsafe { (self.fns.connect.ok_or("DLL not loaded")?)(did, pid, flags, baud, &mut ch) }; self.check(rc)?;
        self.channel_id = Some(ch); Ok(ch)
    }

    pub fn disconnect(&mut self) -> Result<(), String> {
        let ch = self.channel_id.ok_or("No channel")?;
        let rc = unsafe { (self.fns.disconnect.ok_or("DLL not loaded")?)(ch) }; self.check(rc)?;
        self.channel_id = None; Ok(())
    }

    pub fn read_msgs(&self, timeout: u32) -> Result<Vec<Vec<u8>>, String> {
        let ch = self.channel_id.ok_or("No channel")?;
        let f = self.fns.read_msgs.ok_or("DLL not loaded")?;
        let mut n: u32 = 10; let mut msgs = [PassThruMsg::zeroed(); 10];
        let rc = unsafe { f(ch, msgs.as_mut_ptr(), &mut n, timeout) };
        if rc == 15 { return Ok(Vec::new()); } self.check(rc)?;
        Ok(msgs[..n as usize].iter().map(|m| m.get_data()).collect())
    }

    pub fn write_msg(&self, data: &[u8]) -> Result<u32, String> {
        let ch = self.channel_id.ok_or("No channel")?;
        let f = self.fns.write_msgs.ok_or("DLL not loaded")?;
        let msg = PassThruMsg::new(ISO15765, data); let mut n: u32 = 1;
        let rc = unsafe { f(ch, &msg, &mut n, 1000) }; self.check(rc)?; Ok(n)
    }

    pub fn start_filter(&self, ft: u32, mask: &[u8], pat: &[u8], fc: Option<&[u8]>) -> Result<u32, String> {
        let ch = self.channel_id.ok_or("No channel")?;
        let f = self.fns.start_filt.ok_or("DLL not loaded")?;
        let mm = PassThruMsg::new(ISO15765, mask); let pm = PassThruMsg::new(ISO15765, pat);
        let fm = fc.map(|d| PassThruMsg::new(ISO15765, d));
        let fp = fm.as_ref().map(|m| m as *const PassThruMsg).unwrap_or(ptr::null());
        let mut fid: u32 = 0;
        let rc = unsafe { f(ch, ft, &mm, &pm, fp, &mut fid) }; self.check(rc)?; Ok(fid)
    }

    pub fn stop_filter(&self, fid: u32) -> Result<(), String> {
        let ch = self.channel_id.ok_or("No channel")?;
        let rc = unsafe { (self.fns.stop_filt.ok_or("DLL not loaded")?)(ch, fid) }; self.check(rc)
    }

    pub fn clear_rx(&self) -> Result<(), String> {
        let ch = self.channel_id.ok_or("No channel")?;
        let rc = unsafe { (self.fns.ioctl.ok_or("DLL not loaded")?)(ch, CLEAR_RX_BUFFER, ptr::null(), ptr::null_mut()) }; self.check(rc)
    }

    pub fn clear_filters(&self) -> Result<(), String> {
        let ch = self.channel_id.ok_or("No channel")?;
        let rc = unsafe { (self.fns.ioctl.ok_or("DLL not loaded")?)(ch, CLEAR_MSG_FILTERS, ptr::null(), ptr::null_mut()) }; self.check(rc)
    }

    pub fn read_vbatt(&self) -> Result<f32, String> {
        let ch = self.channel_id.ok_or("No channel")?;
        let mut v: u32 = 0;
        let rc = unsafe { (self.fns.ioctl.ok_or("DLL not loaded")?)(ch, READ_VBATT, ptr::null(), &mut v as *mut u32 as *mut c_void) }; self.check(rc)?;
        Ok(v as f32 / 1000.0)
    }

    pub fn set_config(&self, params: &[(u32, u32)]) -> Result<(), String> {
        let ch = self.channel_id.ok_or("No channel")?;
        let f = self.fns.ioctl.ok_or("DLL not loaded")?;
        let mut cfg: Vec<SConfig> = params.iter().map(|(p, v)| SConfig { parameter: *p, value: *v }).collect();
        let cl = SConfigList { num_of_params: cfg.len() as u32, config_ptr: cfg.as_mut_ptr() };
        let rc = unsafe { f(ch, SET_CONFIG, &cl as *const _ as *const c_void, ptr::null_mut()) }; self.check(rc)
    }

    pub fn read_version(&self) -> Result<(String, String, String), String> {
        let d = self.device_id.ok_or("Device not opened")?;
        let f = self.fns.rd_ver.ok_or("DLL not loaded")?;
        let mut fw = [0i8; 80]; let mut dv = [0i8; 80]; let mut av = [0i8; 80];
        let rc = unsafe { f(d, fw.as_mut_ptr(), dv.as_mut_ptr(), av.as_mut_ptr()) }; self.check(rc)?;
        Ok((unsafe { CStr::from_ptr(fw.as_ptr()) }.to_string_lossy().to_string(),
            unsafe { CStr::from_ptr(dv.as_ptr()) }.to_string_lossy().to_string(),
            unsafe { CStr::from_ptr(av.as_ptr()) }.to_string_lossy().to_string()))
    }
}

// ===== PyO3 Wrapper =====
#[pyclass]
pub struct J2534 { inner: Mutex<J2534Api> }

impl J2534 {
    pub fn clone_api_internal(&self) -> Result<J2534Api, String> {
        self.inner.lock().map(|a| a.clone()).map_err(|e| e.to_string())
    }
}

#[pymethods]
impl J2534 {
    #[new] pub fn new() -> Self { Self { inner: Mutex::new(J2534Api::new()) } }
    pub fn is_loaded(&self) -> PyResult<bool> { Ok(self.inner.lock().map_err(|e| PyRuntimeError::new_err(e.to_string()))?.is_loaded()) }
    pub fn load_dll(&self, path: &str) -> PyResult<()> { self.inner.lock().map_err(|e| PyRuntimeError::new_err(e.to_string()))?.load_dll(path).map_err(|e| PyRuntimeError::new_err(e)) }
    #[pyo3(signature = (name=None))]
    pub fn open(&self, name: Option<&str>) -> PyResult<u32> { self.inner.lock().map_err(|e| PyRuntimeError::new_err(e.to_string()))?.open_dev(name).map_err(|e| PyRuntimeError::new_err(e)) }
    pub fn close(&self) -> PyResult<()> { self.inner.lock().map_err(|e| PyRuntimeError::new_err(e.to_string()))?.close_dev().map_err(|e| PyRuntimeError::new_err(e)) }
    pub fn connect(&self, pid: u32, flags: u32, baud: u32) -> PyResult<u32> { self.inner.lock().map_err(|e| PyRuntimeError::new_err(e.to_string()))?.connect(pid, flags, baud).map_err(|e| PyRuntimeError::new_err(e)) }
    pub fn disconnect(&self) -> PyResult<()> { self.inner.lock().map_err(|e| PyRuntimeError::new_err(e.to_string()))?.disconnect().map_err(|e| PyRuntimeError::new_err(e)) }
    pub fn read_msgs(&self, timeout: u32) -> PyResult<Vec<Vec<u8>>> { self.inner.lock().map_err(|e| PyRuntimeError::new_err(e.to_string()))?.read_msgs(timeout).map_err(|e| PyRuntimeError::new_err(e)) }
    pub fn write_msg(&self, data: Vec<u8>) -> PyResult<u32> { self.inner.lock().map_err(|e| PyRuntimeError::new_err(e.to_string()))?.write_msg(&data).map_err(|e| PyRuntimeError::new_err(e)) }
    #[pyo3(signature = (ft, mask, pat, fc=None))]
    pub fn start_filter(&self, ft: u32, mask: Vec<u8>, pat: Vec<u8>, fc: Option<Vec<u8>>) -> PyResult<u32> { self.inner.lock().map_err(|e| PyRuntimeError::new_err(e.to_string()))?.start_filter(ft, &mask, &pat, fc.as_deref()).map_err(|e| PyRuntimeError::new_err(e)) }
    pub fn stop_filter(&self, fid: u32) -> PyResult<()> { self.inner.lock().map_err(|e| PyRuntimeError::new_err(e.to_string()))?.stop_filter(fid).map_err(|e| PyRuntimeError::new_err(e)) }
    pub fn clear_rx_buffer(&self) -> PyResult<()> { self.inner.lock().map_err(|e| PyRuntimeError::new_err(e.to_string()))?.clear_rx().map_err(|e| PyRuntimeError::new_err(e)) }
    pub fn clear_filters(&self) -> PyResult<()> { self.inner.lock().map_err(|e| PyRuntimeError::new_err(e.to_string()))?.clear_filters().map_err(|e| PyRuntimeError::new_err(e)) }
    pub fn read_vbatt(&self) -> PyResult<f32> { self.inner.lock().map_err(|e| PyRuntimeError::new_err(e.to_string()))?.read_vbatt().map_err(|e| PyRuntimeError::new_err(e)) }
    pub fn set_config(&self, params: Vec<(u32, u32)>) -> PyResult<()> { self.inner.lock().map_err(|e| PyRuntimeError::new_err(e.to_string()))?.set_config(&params).map_err(|e| PyRuntimeError::new_err(e)) }
    pub fn read_version(&self) -> PyResult<Vec<String>> { let i = self.inner.lock().map_err(|e| PyRuntimeError::new_err(e.to_string()))?; let (f, d, a) = i.read_version().map_err(|e| PyRuntimeError::new_err(e))?; Ok(vec![f, d, a]) }
    pub fn detect_dll(&self) -> Option<String> { for p in &["op20pt32.dll","op20pt64.dll","vxdiag32.dll","vxdiag64.dll","scanmatik.dll","j2534dotnet.dll","C:\\Windows\\System32\\op20pt32.dll","C:\\Windows\\SysWOW64\\op20pt32.dll"] { if std::path::Path::new(p).exists() || load_win32(p).is_ok() { return Some(p.to_string()); } } None }
}

// ===== CAN Monitor (Rust thread, no GIL) =====
#[pyclass]
pub struct CanMonitorRust {
    running: Arc<AtomicBool>,
    buffer: Arc<Mutex<VecDeque<Vec<u8>>>>,
    thread: Mutex<Option<std::thread::JoinHandle<()>>>,
}

#[pymethods]
impl CanMonitorRust {
    #[new]
    pub fn new(j2534: &J2534) -> PyResult<Self> {
        let _api = j2534.clone_api_internal().map_err(|e| PyRuntimeError::new_err(e))?;
        Ok(CanMonitorRust {
            running: Arc::new(AtomicBool::new(false)),
            buffer: Arc::new(Mutex::new(VecDeque::with_capacity(10000))),
            thread: Mutex::new(None),
        })
    }

    pub fn start(&self, j2534: &J2534, timeout_ms: u32) -> PyResult<()> {
        if self.running.load(Ordering::SeqCst) {
            return Ok(());
        }
        self.running.store(true, Ordering::SeqCst);
        let running = self.running.clone();
        let buffer = self.buffer.clone();
        let api = j2534.clone_api_internal().map_err(|e| PyRuntimeError::new_err(e))?;
        let handle = std::thread::Builder::new()
            .name("can-monitor-rust".into())
            .spawn(move || {
                while running.load(Ordering::SeqCst) {
                    match api.read_msgs(timeout_ms) {
                        Ok(msgs) => {
                            let mut buf = buffer.lock().unwrap();
                            for msg in msgs {
                                if buf.len() >= 10000 { buf.pop_front(); }
                                buf.push_back(msg);
                            }
                        }
                        Err(_) => {}
                    }
                }
            })
            .map_err(|e| PyRuntimeError::new_err(e.to_string()))?;
        *self.thread.lock().map_err(|e| PyRuntimeError::new_err(e.to_string()))? = Some(handle);
        Ok(())
    }

    pub fn stop(&self) -> PyResult<()> {
        self.running.store(false, Ordering::SeqCst);
        if let Some(h) = self.thread.lock().map_err(|e| PyRuntimeError::new_err(e.to_string()))?.take() {
            h.join().map_err(|_| PyRuntimeError::new_err("CAN monitor thread panic"))?;
        }
        Ok(())
    }

    pub fn get_messages(&self, count: usize) -> PyResult<Vec<Vec<u8>>> {
        let buf = self.buffer.lock().map_err(|e| PyRuntimeError::new_err(e.to_string()))?;
        let len = buf.len();
        let start = len.saturating_sub(count);
        Ok(buf.range(start..).cloned().collect())
    }

    pub fn clear(&self) -> PyResult<()> {
        self.buffer.lock().map_err(|e| PyRuntimeError::new_err(e.to_string()))?.clear();
        Ok(())
    }

    pub fn len(&self) -> PyResult<usize> {
        Ok(self.buffer.lock().map_err(|e| PyRuntimeError::new_err(e.to_string()))?.len())
    }

    pub fn is_running(&self) -> bool {
        self.running.load(Ordering::SeqCst)
    }
}
