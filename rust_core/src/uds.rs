// ISO-TP and UDS logic for Rust Core

const SINGLE_FRAME_MAX: usize = 6;
const FIRST_FRAME: u8 = 0x10;
const CONSECUTIVE_FRAME: u8 = 0x20;

/// Build an ISO-TP frame from raw UDS payload
pub(crate) fn build_iso_tp_frame(payload: &[u8]) -> Vec<u8> {
    if payload.len() <= SINGLE_FRAME_MAX {
        let mut frame = vec![payload.len() as u8];
        frame.extend_from_slice(payload);
        return frame;
    }
    let total_len = payload.len();
    let mut frame = vec![FIRST_FRAME | ((total_len >> 8) as u8), (total_len & 0xFF) as u8];
    frame.extend_from_slice(&payload[..SINGLE_FRAME_MAX.min(payload.len())]);

    let mut offset = SINGLE_FRAME_MAX.min(payload.len());
    let mut seq = 1u8;
    while offset < total_len {
        let end = (offset + SINGLE_FRAME_MAX).min(total_len);
        let chunk = &payload[offset..end];
        frame.push(CONSECUTIVE_FRAME | seq);
        frame.extend_from_slice(chunk);
        seq = (seq + 1) % 16;
        offset = end;
    }
    frame
}

/// Parse ISO-TP responses from a list of raw frame byte buffers
pub fn parse_iso_tp_response(raw_frames: &[Vec<u8>]) -> Vec<u8> {
    let mut all_data = Vec::new();
    for frame in raw_frames {
        if frame.is_empty() { continue; }
        let pci = frame[0];
        if pci <= SINGLE_FRAME_MAX as u8 {
            // Single frame
            let len = pci as usize;
            all_data.extend_from_slice(&frame[1..1 + len.min(frame.len() - 1)]);
        } else if (pci & 0xF0) == FIRST_FRAME {
            // First frame
            let total_len = (((pci & 0x0F) as usize) << 8) | frame[1] as usize;
            let chunk_end = (2 + SINGLE_FRAME_MAX).min(frame.len());
            all_data.extend_from_slice(&frame[2..chunk_end]);
            // Remaining consecutive frames embedded in same buffer
            let mut remaining = total_len.saturating_sub(chunk_end.saturating_sub(2));
            let mut idx = chunk_end;
            while remaining > 0 && idx < frame.len() {
                let _cf_pci = frame[idx] & 0x0F;
                let cf_len = SINGLE_FRAME_MAX.min(remaining);
                let start = idx + 1;
                let end = (start + cf_len).min(frame.len());
                all_data.extend_from_slice(&frame[start..end]);
                remaining = remaining.saturating_sub(cf_len);
                idx = end;
            }
        } else if (pci & 0xF0) == CONSECUTIVE_FRAME {
            let block_len = SINGLE_FRAME_MAX.min(frame.len() - 1);
            all_data.extend_from_slice(&frame[1..1 + block_len]);
        }
        // Flow control frames are ignored
    }
    all_data
}

/// Format a DTC value (4 bytes packed) as string
pub fn format_dtc(dtc_val: u32) -> String {
    let b0 = ((dtc_val >> 24) & 0xFF) as u8;
    let b1 = ((dtc_val >> 16) & 0xFF) as u8;
    let b2 = ((dtc_val >> 8) & 0xFF) as u8;
    let _b3 = (dtc_val & 0xFF) as u8;
    let group = match b0 >> 4 {
        0 => "P", 1 => "C", 2 => "B", 3 => "U",
        _ => "?",
    };
    let sub = (b0 & 0x0F) as u8;
    let code = ((b1 as u16) << 8) | b2 as u16;
    format!("{}{:01X}{:04X}", group, sub, code)
}

pub struct UdsClientCore;

impl UdsClientCore {
    pub fn new() -> Self { Self }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_build_single_frame() {
        let result = build_iso_tp_frame(&[0x10, 0x03, 0x01]);
        assert_eq!(result, vec![3, 0x10, 0x03, 0x01]);
    }

    #[test]
    fn test_build_multi_frame() {
        let data: Vec<u8> = (0..12).collect();
        let result = build_iso_tp_frame(&data);
        assert!(result.len() > 12);
        assert_eq!(result[0] & 0xF0, FIRST_FRAME);
    }

    #[test]
    fn test_parse_single_frame() {
        let frames = vec![vec![3, 0x10, 0x03, 0x01]];
        let result = parse_iso_tp_response(&frames);
        assert_eq!(result, vec![0x10, 0x03, 0x01]);
    }

    #[test]
    fn test_format_dtc() {
        assert_eq!(format_dtc(0x04812A00), "P0812");
        assert_eq!(format_dtc(0x0904B000), "C904B");
    }
}
