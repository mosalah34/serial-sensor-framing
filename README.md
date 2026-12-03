# serial-sensor-framing

Dependency-free Python for sending sensor packets over a serial link (UART, RS-485, a radio module) and knowing which ones arrived intact.

| Piece | Purpose |
|---|---|
| `crc16_ccitt(data)` | CRC-16/CCITT-FALSE, check value `0x29B1` for `b"123456789"` |
| `cobs_encode` / `cobs_decode` | Consistent Overhead Byte Stuffing: removes `0x00` from the data so `0x00` can mark the end of a frame |
| `encode_frame(payload)` | payload + CRC16, COBS encoded, ends with `0x00` |
| `FrameDecoder` | Feed bytes in any chunk size, get back CRC-checked payloads. Bad frames are dropped and counted, and the decoder resynchronises at the next `0x00` |

## Example

```python
import struct
from serial_framing import encode_frame, FrameDecoder

wire = encode_frame(struct.pack(">Bh", 1, 2150))   # sensor 1, 21.50 C as an integer

dec = FrameDecoder()
for chunk in read_serial():                        # your own byte source
    for payload in dec.feed(chunk):
        sensor_id, temp_x100 = struct.unpack(">Bh", payload)
print(dec.bad_frames)
```

## Demo

```bash
python -m serial_framing
```

```
Synthetic readings with simulated bit errors.
sent 20 frames, decoded 17 good, dropped 3 bad
```

The demo packs made-up readings, flips three random bits in the stream and feeds it in odd-sized chunks. It is a simulation, not a capture from a real link.

## Tests

```bash
pip install pytest
pytest
```

Tests include the standard CRC check value, known COBS vectors, round trips across the 254-byte block boundary, every single-bit flip of a frame (a corrupt frame never produces wrong data), recovery after a bad frame and oversized frames.

## Limits

- CRC-16 detects errors, it does not correct them. There is no retransmission or acknowledgement.
- Frames over `max_frame` bytes (default 1024) are dropped.
- Plain Python. For an ESP32 or Arduino, port the same algorithms to MicroPython or C.
- Not tested on real hardware or a real serial link.
