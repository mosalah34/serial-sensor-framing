"""CRC-16 and COBS framing for sensor packets over a serial link."""
from .crc import crc16_ccitt
from .cobs import cobs_encode, cobs_decode, CobsError
from .framer import encode_frame, FrameDecoder

__all__ = ["crc16_ccitt", "cobs_encode", "cobs_decode", "CobsError",
           "encode_frame", "FrameDecoder"]
