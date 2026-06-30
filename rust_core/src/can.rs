use pyo3::prelude::*;
use pyo3::types::PyDict;

const KNOWN_IDS: &[(u32, &str)] = &[
    (0x316, "DME Engine"),
    (0x329, "ABS/DSC"),
    (0x345, "EGS Trans"),
    (0x3B6, "KOMBI Cluster"),
    (0x3C0, "CAS Access"),
    (0x3CB, "FRM Module"),
    (0x3D0, "IHKA Climate"),
    (0x3D5, "SZL Steering"),
    (0x3E0, "M-ASK Radio"),
    (0x3E4, "CCC/CIC Nav"),
    (0x3E8, "RDC Tire"),
    (0x3ED, "REM Rear"),
    (0x3F0, "JBBF Body"),
    (0x3F5, "EPS Steering"),
    (0x3FA, "TPM Tire"),
    (0x400, "DSC2"),
    (0x420, "EDC Susp"),
    (0x430, "ABS2"),
    (0x440, "DME2"),
    (0x4A0, "SINE Power"),
    (0x530, "TCU Tele"),
    (0x540, "AMP Audio"),
    (0x560, "SVS Voice"),
    (0x5A0, "HUD HeadUp"),
    (0x5E0, "NVE Nav"),
    (0x612, "PT-CAN DME"),
    (0x613, "PT-CAN AGS"),
    (0x614, "PT-CAN DSC"),
    (0x615, "PT-CAN EDC"),
    (0x618, "F-CAN Kombi"),
    (0x619, "F-CAN CAS"),
    (0x61A, "F-CAN FRM"),
    (0x61B, "F-CAN IHKA"),
];

pub fn known_name(arb_id: u32) -> String {
    KNOWN_IDS.iter()
        .find(|(id, _)| *id == arb_id)
        .map(|(_, name)| name.to_string())
        .unwrap_or_else(|| format!("ECU 0x{arb_id:03X}"))
}

#[derive(Clone, Debug)]
pub struct CanMessage {
    pub arb_id: u32,
    pub data: Vec<u8>,
    pub timestamp: f64,
    pub source: String,
}

impl CanMessage {
    pub fn new(arb_id: u32, data: Vec<u8>, timestamp: f64) -> Self {
        let source = known_name(arb_id);
        Self { arb_id, data, timestamp, source }
    }

    pub fn to_py_dict<'py>(&self, py: Python<'py>) -> Bound<'py, PyDict> {
        let dict = PyDict::new(py);
        dict.set_item("arb_id", self.arb_id).ok();
        dict.set_item("data", self.data.clone()).ok();
        dict.set_item("timestamp", self.timestamp).ok();
        dict.set_item("source", self.source.clone()).ok();
        dict.set_item("dlc", self.data.len()).ok();
        dict
    }
}

pub struct CanMonitorCore {
    buffer: Vec<CanMessage>,
    max_size: usize,
}

impl CanMonitorCore {
    pub fn new() -> Self {
        Self { buffer: Vec::with_capacity(1024), max_size: 10000 }
    }

    pub fn push(&mut self, arb_id: u32, data: Vec<u8>, timestamp: f64) {
        if self.buffer.len() >= self.max_size {
            self.buffer.remove(0);
        }
        self.buffer.push(CanMessage::new(arb_id, data, timestamp));
    }

    pub fn buffer(&self) -> &[CanMessage] {
        &self.buffer
    }

    pub fn len(&self) -> usize {
        self.buffer.len()
    }

    pub fn clear(&mut self) {
        self.buffer.clear();
    }
}
