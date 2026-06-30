use pyo3::prelude::*;
use pyo3::exceptions::PyRuntimeError;
use pyo3::types::PyDict;
use std::sync::Mutex;

mod can;
mod uds;
mod j2534;
mod uds_full;

use can::CanMonitorCore;
use uds::UdsClientCore;
use j2534::CanMonitorRust;

#[pyclass]
pub struct CanCore {
    inner: Mutex<CanMonitorCore>,
}

#[pymethods]
impl CanCore {
    #[new]
    pub fn new() -> Self {
        Self { inner: Mutex::new(CanMonitorCore::new()) }
    }

    pub fn push_message(&self, arb_id: u32, data: Vec<u8>, timestamp: f64) -> PyResult<()> {
        let mut inner = self.inner.lock().map_err(|e| PyRuntimeError::new_err(e.to_string()))?;
        inner.push(arb_id, data, timestamp);
        Ok(())
    }

    pub fn get_buffer<'py>(&self, py: Python<'py>, count: usize) -> PyResult<Vec<Bound<'py, PyDict>>> {
        let inner = self.inner.lock().map_err(|e| PyRuntimeError::new_err(e.to_string()))?;
        let msgs: Vec<_> = inner.buffer().iter().rev().take(count).rev().collect();
        let result: Vec<Bound<'py, PyDict>> = msgs.iter().map(|m| {
            let d = PyDict::new(py);
            d.set_item("arb_id", m.arb_id).ok();
            d.set_item("data", m.data.clone()).ok();
            d.set_item("timestamp", m.timestamp).ok();
            d.set_item("source", m.source.clone()).ok();
            d.set_item("dlc", m.data.len()).ok();
            d
        }).collect();
        Ok(result)
    }

    pub fn clear(&self) -> PyResult<()> {
        let mut inner = self.inner.lock().map_err(|e| PyRuntimeError::new_err(e.to_string()))?;
        inner.clear();
        Ok(())
    }

    pub fn len(&self) -> PyResult<usize> {
        let inner = self.inner.lock().map_err(|e| PyRuntimeError::new_err(e.to_string()))?;
        Ok(inner.len())
    }

    #[staticmethod]
    pub fn parse_known_id(arb_id: u32) -> String {
        can::known_name(arb_id)
    }
}

#[pyclass]
pub struct UdsCore {
    inner: Mutex<UdsClientCore>,
}

#[pymethods]
impl UdsCore {
    #[new]
    pub fn new() -> Self {
        Self { inner: Mutex::new(UdsClientCore::new()) }
    }

    pub fn build_iso_tp_frame(&self, data: Vec<u8>) -> Vec<u8> {
        uds::build_iso_tp_frame(&data)
    }

    pub fn parse_iso_tp_response(&self, frames: Vec<Vec<u8>>) -> Vec<u8> {
        uds::parse_iso_tp_response(&frames)
    }

    #[staticmethod]
    pub fn decode_vin(data: Vec<u8>) -> String {
        String::from_utf8_lossy(&data).trim_matches('\x00').to_string()
    }

    #[staticmethod]
    pub fn format_dtc(dtc_val: u32) -> String {
        uds::format_dtc(dtc_val)
    }
}

#[pymodule]
fn rust_core(m: &Bound<'_, pyo3::types::PyModule>) -> PyResult<()> {
    m.add_class::<CanCore>()?;
    m.add_class::<UdsCore>()?;
    m.add_class::<j2534::J2534>()?;
    m.add_class::<uds_full::UdsClientPy>()?;
    m.add_class::<CanMonitorRust>()?;
    m.add("__version__", "0.1.0")?;
    Ok(())
}
