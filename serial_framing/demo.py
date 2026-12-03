import random
import struct

from . import encode_frame, FrameDecoder


def main():
    rng = random.Random(4)
    # made-up readings: (sensor id, temperature x100) packed as 3 bytes
    readings = [(1, 2150 + i) for i in range(20)]
    stream = bytearray()
    for sid, t in readings:
        stream += encode_frame(struct.pack(">Bh", sid, t))
    for _ in range(3):  # flip bits in three random places
        stream[rng.randrange(len(stream))] ^= 1 << rng.randrange(8)
    dec = FrameDecoder()
    got = []
    for i in range(0, len(stream), 7):   # arrives in odd-sized chunks
        got += dec.feed(bytes(stream[i:i + 7]))
    print("Synthetic readings with simulated bit errors.")
    print(f"sent {len(readings)} frames, decoded {len(got)} good, dropped {dec.bad_frames} bad")


if __name__ == "__main__":
    main()
