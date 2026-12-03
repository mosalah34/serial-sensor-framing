"""Consistent Overhead Byte Stuffing: removes 0x00 from data so 0x00 can mark frame ends."""


class CobsError(ValueError):
    pass


def cobs_encode(data: bytes) -> bytes:
    out = bytearray()
    block = bytearray()
    for b in data:
        if b == 0:
            out.append(len(block) + 1)
            out += block
            block.clear()
        else:
            block.append(b)
            if len(block) == 254:
                out.append(255)
                out += block
                block.clear()
    out.append(len(block) + 1)
    out += block
    return bytes(out)


def cobs_decode(data: bytes) -> bytes:
    out = bytearray()
    i, n = 0, len(data)
    if n == 0:
        raise CobsError("empty input")
    while i < n:
        code = data[i]
        if code == 0:
            raise CobsError("zero byte inside encoded data")
        end = i + code
        if end > n:
            raise CobsError("block runs past end of data")
        out += data[i + 1:end]
        i = end
        if code != 255 and i < n:
            out.append(0)
    return bytes(out)
