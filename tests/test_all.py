import os
import random
import pytest
from serial_framing import (crc16_ccitt, cobs_encode, cobs_decode, CobsError,
                            encode_frame, FrameDecoder)


def test_crc_check_value():
    assert crc16_ccitt(b"123456789") == 0x29B1


@pytest.mark.parametrize("data,enc", [
    (b"", b"\x01"), (b"\x00", b"\x01\x01"), (b"\x00\x00", b"\x01\x01\x01"),
    (b"\x11\x22\x00\x33", b"\x03\x11\x22\x02\x33"), (b"\x11\x22\x33\x44", b"\x05\x11\x22\x33\x44"),
])
def test_cobs_known_vectors(data, enc):
    assert cobs_encode(data) == enc
    assert cobs_decode(enc) == data


def test_cobs_roundtrip_random_including_long_runs():
    rng = random.Random(5)
    for n in [0, 1, 253, 254, 255, 256, 508, 1000]:
        for _ in range(20):
            d = bytes(rng.choice([0, 1, 255, rng.randrange(256)]) for _ in range(n))
            e = cobs_encode(d)
            assert 0 not in e and cobs_decode(e) == d
        d = bytes(range(1, 256)) * 3
        assert cobs_decode(cobs_encode(d)) == d


def test_cobs_rejects_bad():
    for bad in [b"", b"\x00", b"\x05\x01"]:
        with pytest.raises(CobsError):
            cobs_decode(bad)


def test_frame_roundtrip_in_chunks():
    payloads = [b"", b"hi", b"\x00\x01\x00", os.urandom(300)]
    stream = b"".join(encode_frame(p) for p in payloads)
    dec, got = FrameDecoder(), []
    for i in range(0, len(stream), 3):
        got += dec.feed(stream[i:i + 3])
    assert got == payloads and dec.bad_frames == 0


def test_single_bit_flip_never_yields_wrong_payload():
    good = encode_frame(b"temperature=21.5")
    for pos in range(len(good) - 1):
        for bit in range(8):
            bad = bytearray(good)
            bad[pos] ^= 1 << bit
            dec = FrameDecoder()
            out = dec.feed(bytes(bad) + good)
            assert out[-1] == b"temperature=21.5"   # the clean frame always gets through
            assert all(o == b"temperature=21.5" for o in out)   # a corrupt frame never yields wrong data


def test_corrupt_frame_is_dropped_and_stream_recovers():
    a, b = encode_frame(b"one"), encode_frame(b"two")
    bad = bytearray(a)
    bad[2] ^= 0xFF
    dec = FrameDecoder()
    assert dec.feed(bytes(bad) + b) == [b"two"] and dec.bad_frames == 1


def test_oversized_frame_dropped():
    dec = FrameDecoder(max_frame=10)
    out = dec.feed(b"\x01" * 50 + b"\x00" + encode_frame(b"ok"))
    assert out == [b"ok"] and dec.bad_frames == 1
