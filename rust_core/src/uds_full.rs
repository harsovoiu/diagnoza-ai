use crate::j2534::J2534Api;

// UDS Service IDs
const DIAGNOSTIC_SESSION_CONTROL: u8 = 0x10;
const ECU_RESET: u8 = 0x11;
const CLEAR_DIAGNOSTIC_INFO: u8 = 0x14;
const READ_DTC_INFORMATION: u8 = 0x19;
const READ_DATA_BY_IDENTIFIER: u8 = 0x22;
const WRITE_DATA_BY_IDENTIFIER: u8 = 0x2E;
const ROUTINE_CONTROL: u8 = 0x31;
const TESTER_PRESENT: u8 = 0x3E;
const SECURITY_ACCESS: u8 = 0x27;

// CAN IDs
const CAN_ID_REQUEST: u32 = 0x7E0;
const CAN_ID_RESPONSE: u32 = 0x7E8;
const FLOW_CONTROL_FILTER: u32 = 0x03;
const P2_TIMEOUT_MS: u32 = 1500;

use crate::uds::{build_iso_tp_frame, parse_iso_tp_response};

pub struct UdsClient {
    api: std::sync::Mutex<J2534Api>,
    tx_id: u32,
    rx_id: u32,
    session_open: bool,
}

pub struct UdsError(String);

impl std::fmt::Display for UdsError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "UDS error: {}", self.0)
    }
}

impl From<String> for UdsError {
    fn from(s: String) -> Self { UdsError(s) }
}

impl UdsClient {
    pub fn new(api: J2534Api) -> Self {
        UdsClient {
            api: std::sync::Mutex::new(api),
            tx_id: CAN_ID_REQUEST,
            rx_id: CAN_ID_RESPONSE,
            session_open: false,
        }
    }

    fn send_request(&self, payload: &[u8]) -> Result<Vec<u8>, String> {
        let api = self.api.lock().map_err(|e| e.to_string())?;
        let frame = build_iso_tp_frame(payload);
        let mut msg = Vec::with_capacity(4 + frame.len());
        msg.extend_from_slice(&self.tx_id.to_le_bytes());
        msg.extend_from_slice(&frame);
        api.write_msg(&msg)?;
        let raw = api.read_msgs(P2_TIMEOUT_MS)?;
        if raw.is_empty() { return Err("No response from ECU".to_string()); }
        let resp = parse_iso_tp_response(&raw);
        if resp.is_empty() { return Err("Empty response".to_string()); }
        if resp[0] == 0x7F {
            let nrc = *resp.get(2).unwrap_or(&0x10);
            let sid = *resp.get(1).unwrap_or(&0x00);
            return Err(format!("NRC 0x{nrc:02X} for SID 0x{sid:02X}"));
        }
        Ok(resp)
    }

    pub fn setup_filters(&self) -> Result<(), String> {
        let api = self.api.lock().map_err(|e| e.to_string())?;
        let mask = (0xFFFFFFFFu32).to_le_bytes().to_vec();
        let pattern = self.tx_id.to_le_bytes().to_vec();
        let flow_control = self.rx_id.to_le_bytes().to_vec();
        let _fid = api.start_filter(FLOW_CONTROL_FILTER, &mask, &pattern, Some(&flow_control))?;
        Ok(())
    }

    pub fn open_session(&mut self, session_type: u8) -> Result<Vec<u8>, String> {
        self.setup_filters()?;
        let resp = self.send_request(&[DIAGNOSTIC_SESSION_CONTROL, session_type])?;
        self.session_open = true;
        Ok(resp)
    }

    pub fn close_session(&mut self) {
        self.session_open = false;
    }

    pub fn tester_present(&self) -> Result<(), String> {
        match self.send_request(&[TESTER_PRESENT, 0x00]) {
            Ok(_) => Ok(()),
            Err(_) => Ok(()), // timeout is acceptable
        }
    }

    pub fn read_dtc(&self, dtc_format: u8) -> Result<Vec<u32>, String> {
        let resp = self.send_request(&[READ_DTC_INFORMATION, 0x02, dtc_format])?;
        let mut dtcs = Vec::new();
        if resp.len() > 3 {
            let data = &resp[3..];
            for chunk in data.chunks(4) {
                if chunk.len() == 4 {
                    let val = (chunk[0] as u32) << 24 | (chunk[1] as u32) << 16 | (chunk[2] as u32) << 8 | chunk[3] as u32;
                    dtcs.push(val);
                }
            }
        }
        Ok(dtcs)
    }

    pub fn clear_dtc(&self) -> Result<Vec<u8>, String> {
        self.send_request(&[CLEAR_DIAGNOSTIC_INFO, 0x00])
    }

    pub fn read_data_by_id(&self, did: u16) -> Result<Vec<u8>, String> {
        let resp = self.send_request(&[READ_DATA_BY_IDENTIFIER, (did >> 8) as u8, did as u8])?;
        if resp.len() > 3 { Ok(resp[3..].to_vec()) } else { Ok(Vec::new()) }
    }

    pub fn write_data_by_id(&self, did: u16, data: &[u8]) -> Result<Vec<u8>, String> {
        let mut payload = vec![WRITE_DATA_BY_IDENTIFIER, (did >> 8) as u8, did as u8];
        payload.extend_from_slice(data);
        self.send_request(&payload)
    }

    pub fn security_access(&self, access_type: u8, data: Option<&[u8]>) -> Result<Vec<u8>, String> {
        let mut payload = vec![SECURITY_ACCESS, access_type];
        if let Some(d) = data { payload.extend_from_slice(d); }
        let resp = self.send_request(&payload)?;
        if resp.len() > 2 { Ok(resp[2..].to_vec()) } else { Ok(Vec::new()) }
    }

    pub fn routine_control(&self, rtype: u8, rid: u16, data: Option<&[u8]>) -> Result<Vec<u8>, String> {
        let mut payload = vec![ROUTINE_CONTROL, rtype, (rid >> 8) as u8, rid as u8];
        if let Some(d) = data { payload.extend_from_slice(d); }
        let resp = self.send_request(&payload)?;
        if resp.len() > 3 { Ok(resp[3..].to_vec()) } else { Ok(Vec::new()) }
    }

    pub fn ecu_reset(&self, reset_type: u8) -> Result<Vec<u8>, String> {
        let resp = self.send_request(&[ECU_RESET, reset_type])?;
        if resp.len() > 2 { Ok(resp[2..].to_vec()) } else { Ok(Vec::new()) }
    }

    pub fn read_vin(&self) -> Result<String, String> {
        let data = self.read_data_by_id(0xF190).or_else(|_| self.read_data_by_id(0x2211))?;
        Ok(String::from_utf8_lossy(&data).trim_matches('\x00').to_string())
    }

    pub fn send_raw(&self, payload: &[u8]) -> Result<Vec<u8>, String> {
        let api = self.api.lock().map_err(|e| e.to_string())?;
        let mut msg = Vec::with_capacity(4 + payload.len());
        msg.extend_from_slice(&self.tx_id.to_le_bytes());
        msg.extend_from_slice(payload);
        api.write_msg(&msg)?;
        let raw = api.read_msgs(P2_TIMEOUT_MS)?;
        Ok(parse_iso_tp_response(&raw))
    }
}

// ===== PyO3 UdsClient Wrapper =====
use pyo3::prelude::*;
use pyo3::exceptions::PyRuntimeError;
use std::sync::Mutex;
use crate::j2534::J2534;

#[pyclass]
pub struct UdsClientPy {
    inner: Mutex<UdsClient>,
}

#[pymethods]
impl UdsClientPy {
    #[pyo3(signature = (j2534=None))]
    #[new]
    pub fn new(j2534: Option<&J2534>) -> PyResult<Self> {
        let api = match j2534 {
            Some(j) => j.clone_api_internal().map_err(|e| PyRuntimeError::new_err(e))?,
            None => J2534Api::new(),
        };
        Ok(UdsClientPy { inner: Mutex::new(UdsClient::new(api)) })
    }

    pub fn setup_filters(&self) -> PyResult<()> {
        self.inner.lock().map_err(|e| PyRuntimeError::new_err(e.to_string()))?.setup_filters().map_err(|e| PyRuntimeError::new_err(e))
    }

    pub fn open_session(&self, session_type: u8) -> PyResult<Vec<u8>> {
        let mut inner = self.inner.lock().map_err(|e| PyRuntimeError::new_err(e.to_string()))?;
        inner.open_session(session_type).map_err(|e| PyRuntimeError::new_err(e))
    }

    pub fn close_session(&self) {
        if let Ok(mut inner) = self.inner.lock() { inner.close_session(); }
    }

    pub fn tester_present(&self) -> PyResult<()> {
        self.inner.lock().map_err(|e| PyRuntimeError::new_err(e.to_string()))?.tester_present().map_err(|e| PyRuntimeError::new_err(e))
    }

    pub fn read_dtc(&self, dtc_format: u8) -> PyResult<Vec<u32>> {
        self.inner.lock().map_err(|e| PyRuntimeError::new_err(e.to_string()))?.read_dtc(dtc_format).map_err(|e| PyRuntimeError::new_err(e))
    }

    pub fn clear_dtc(&self) -> PyResult<Vec<u8>> {
        self.inner.lock().map_err(|e| PyRuntimeError::new_err(e.to_string()))?.clear_dtc().map_err(|e| PyRuntimeError::new_err(e))
    }

    pub fn read_data_by_id(&self, did: u16) -> PyResult<Vec<u8>> {
        self.inner.lock().map_err(|e| PyRuntimeError::new_err(e.to_string()))?.read_data_by_id(did).map_err(|e| PyRuntimeError::new_err(e))
    }

    pub fn write_data_by_id(&self, did: u16, data: Vec<u8>) -> PyResult<Vec<u8>> {
        self.inner.lock().map_err(|e| PyRuntimeError::new_err(e.to_string()))?.write_data_by_id(did, &data).map_err(|e| PyRuntimeError::new_err(e))
    }

    #[pyo3(signature = (access_type, data=None))]
    pub fn security_access(&self, access_type: u8, data: Option<Vec<u8>>) -> PyResult<Vec<u8>> {
        self.inner.lock().map_err(|e| PyRuntimeError::new_err(e.to_string()))?.security_access(access_type, data.as_deref()).map_err(|e| PyRuntimeError::new_err(e))
    }

    #[pyo3(signature = (rtype, rid, data=None))]
    pub fn routine_control(&self, rtype: u8, rid: u16, data: Option<Vec<u8>>) -> PyResult<Vec<u8>> {
        self.inner.lock().map_err(|e| PyRuntimeError::new_err(e.to_string()))?.routine_control(rtype, rid, data.as_deref()).map_err(|e| PyRuntimeError::new_err(e))
    }

    pub fn ecu_reset(&self, reset_type: u8) -> PyResult<Vec<u8>> {
        self.inner.lock().map_err(|e| PyRuntimeError::new_err(e.to_string()))?.ecu_reset(reset_type).map_err(|e| PyRuntimeError::new_err(e))
    }

    pub fn read_vin(&self) -> PyResult<String> {
        self.inner.lock().map_err(|e| PyRuntimeError::new_err(e.to_string()))?.read_vin().map_err(|e| PyRuntimeError::new_err(e))
    }

    pub fn send_raw(&self, payload: Vec<u8>) -> PyResult<Vec<u8>> {
        self.inner.lock().map_err(|e| PyRuntimeError::new_err(e.to_string()))?.send_raw(&payload).map_err(|e| PyRuntimeError::new_err(e))
    }
}
