class UDSServices:
    DIAGNOSTIC_SESSION_CONTROL = 0x10
    ECU_RESET = 0x11
    CLEAR_DIAGNOSTIC_INFO = 0x14
    READ_DTC_INFORMATION = 0x19
    READ_DATA_BY_IDENTIFIER = 0x22
    READ_DATA_BY_PERIODIC_ID = 0x2A
    WRITE_DATA_BY_IDENTIFIER = 0x2E
    ROUTINE_CONTROL = 0x31
    REQUEST_DOWNLOAD = 0x34
    REQUEST_UPLOAD = 0x35
    TRANSFER_DATA = 0x36
    REQUEST_TRANSFER_EXIT = 0x37
    WRITE_MEMORY_BY_ADDRESS = 0x3D
    TESTER_PRESENT = 0x3E
    SECURITY_ACCESS = 0x27
    COMMUNICATION_CONTROL = 0x28
    AUTHENTICATION = 0x29
    CONTROL_DTC_SETTINGS = 0x85
    RESPONSE_ON_EVENT = 0x86
    LINK_CONTROL = 0x87
    READ_SCALING_DATA = 0x24

class DiagnosticSession:
    DEFAULT = 0x01
    PROGRAMMING = 0x02
    EXTENDED = 0x03
    SAFETY = 0x04

class DTCFormat:
    ISO15031_6 = 0x00
    ISO14229_1 = 0x01
    SAE_J1939_73 = 0x02
    ISO_11992_4 = 0x03
    MANUFACTURER_SPECIFIC = 0x7F

class ECUResetType:
    HARD_RESET = 0x01
    KEY_OFF_ON = 0x02
    SOFT_RESET = 0x03
    ENABLE_RAPID_POWER_SHUTDOWN = 0x04
    DISABLE_RAPID_POWER_SHUTDOWN = 0x05

class RoutineControlType:
    START = 0x01
    STOP = 0x02
    REQUEST_RESULTS = 0x03

class SecurityAccessType:
    REQUEST_SEED = 0x01
    SEND_KEY = 0x02
    REQUEST_SEED_EXTENDED = 0x03
    SEND_KEY_EXTENDED = 0x04

DTC_DESCRIPTIONS = {
    0x0: "P0000 - No error",
    0x1000: "P0100 - MAF/VAF circuit",
    0x2000: "P0200 - Injector circuit",
    0x3000: "P0300 - Random misfire",
    0x4000: "P0400 - EGR flow",
    0x5000: "P0500 - VSS circuit",
    0x6000: "P0600 - Internal ECM",
    0x7000: "P0700 - Transmission",
    0x8000: "P0800 - Transfer case",
    0x9000: "P0900 - Actuator",
    0xA000: "P0A00 - Motor electronics",
    0xB000: "P0B00 - HV battery",
}

class NegativeResponseCode:
    GENERAL_REJECT = 0x10
    SERVICE_NOT_SUPPORTED = 0x11
    SUBFUNCTION_NOT_SUPPORTED = 0x12
    INCORRECT_MESSAGE_LENGTH = 0x13
    RESPONSE_TOO_LONG = 0x14
    BUSY_REPEAT_REQUEST = 0x21
    CONDITIONS_NOT_CORRECT = 0x22
    REQUEST_SEQUENCE_ERROR = 0x24
    NO_RESPONSE_FROM_SUBNET = 0x25
    FAILURE_PREVENTS_ACTION = 0x26
    REQUEST_OUT_OF_RANGE = 0x31
    SECURITY_ACCESS_DENIED = 0x33
    INVALID_KEY = 0x35
    EXCEEDED_NUMBER_OF_ATTEMPTS = 0x36
    REQUIRED_TIME_DELAY_NOT_EXPIRED = 0x37
    UPLOAD_DOWNLOAD_NOT_ACCEPTED = 0x70
    TRANSFER_DATA_SUSPENDED = 0x71
    GENERAL_PROGRAMMING_FAILURE = 0x72
    WRONG_BLOCK_SEQUENCE = 0x73
    REQUEST_CORRECTLY_RECEIVED_RESPONSE_PENDING = 0x78
    SUBFUNCTION_NOT_SUPPORTED_IN_ACTIVE_SESSION = 0x7E
    SERVICE_NOT_SUPPORTED_IN_ACTIVE_SESSION = 0x7F
    VOLTAGE_TOO_HIGH = 0x92
    VOLTAGE_TOO_LOW = 0x93

NEGATIVE_RESPONSE_MESSAGES = {
    0x10: "General reject",
    0x11: "Service not supported",
    0x12: "Sub-function not supported",
    0x13: "Incorrect message length",
    0x14: "Response too long",
    0x21: "Busy, repeat request",
    0x22: "Conditions not correct",
    0x24: "Request sequence error",
    0x25: "No response from subnet",
    0x26: "Failure prevents action",
    0x31: "Request out of range",
    0x33: "Security access denied",
    0x35: "Invalid key",
    0x36: "Exceeded number of attempts",
    0x37: "Required time delay not expired",
    0x70: "Upload/download not accepted",
    0x71: "Transfer data suspended",
    0x72: "General programming failure",
    0x73: "Wrong block sequence",
    0x78: "Request received, response pending",
    0x7E: "Sub-function not supported in active session",
    0x7F: "Service not supported in active session",
    0x92: "Voltage too high",
    0x93: "Voltage too low",
}
