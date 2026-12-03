from __future__ import annotations

from .cobs import cobs_encode, cobs_decode, CobsError
from .crc import crc16_ccitt


def encode_frame(payload: bytes) -> bytes:
    """payload + CRC16 (big endian), COBS encoded, terminated by 0x00."""
    body = payload + crc16_ccitt(payload).to_bytes(2, "big")
    return cobs_encode(body) + b"\x00"


class FrameDecoder:
    """Feed bytes as they arrive; get back complete, CRC-checked payloads.

    Corrupt frames are dropped and counted, never raised, so one bad packet
    cannot stop the stream. The decoder resynchronises at the next 0x00.
    """

    def __init__(self, max_frame: int = 1024):
        self.max_frame = max_frame
        self._buf = bytearray()
        self._overflow = False
        self.bad_frames = 0

    def feed(self, data: bytes):
        frames = []
        for b in data:
            if b != 0:
                if len(self._buf) < self.max_frame:
                    self._buf.append(b)
                else:
                    self._overflow = True
                continue
            raw, self._buf = bytes(self._buf), bytearray()
            overflow, self._overflow = self._overflow, False
            if not raw and not overflow:
                continue  # empty frame, e.g. leading delimiter
            payload = None if overflow else self._check(raw)
            if payload is None:
                self.bad_frames += 1
            else:
                frames.append(payload)
        return frames

    @staticmethod
    def _check(raw):
        try:
            body = cobs_decode(raw)
        except CobsError:
            return None
        if len(body) < 2:
            return None
        payload, crc = body[:-2], int.from_bytes(body[-2:], "big")
        return payload if crc16_ccitt(payload) == crc else None
