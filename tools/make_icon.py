"""Generate assets/icon.ico (and assets/icon.png) with no third-party libraries.
Rounded teal square with a white down-arrow over a tray line.
Usage: py tools/make_icon.py
"""
import os
import struct
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets")


def draw(n):
    """Return RGBA bytes for an n x n icon, 4x supersampled."""
    ss = 4
    N = n * ss
    px = bytearray(n * n * 4)
    r = 0.22 * N  # corner radius

    def inside_rounded(x, y):
        cx = min(max(x, r), N - r)
        cy = min(max(y, r), N - r)
        return (x - cx) ** 2 + (y - cy) ** 2 <= r * r

    def in_arrow(x, y):
        u, v = x / N, y / N
        if 0.44 <= u <= 0.56 and 0.18 <= v <= 0.52:   # shaft
            return True
        if 0.40 <= v <= 0.66:                         # head (triangle)
            half = (0.66 - v) / 0.26 * 0.22
            if abs(u - 0.5) <= half:
                return True
        if 0.74 <= v <= 0.82 and 0.24 <= u <= 0.76:   # tray line
            return True
        return False

    for py in range(n):
        for pxi in range(n):
            acc = [0, 0, 0, 0]
            for sy in range(ss):
                for sx in range(ss):
                    x = pxi * ss + sx + 0.5
                    y = py * ss + sy + 0.5
                    if not inside_rounded(x, y):
                        continue
                    if in_arrow(x, y):
                        c = (255, 255, 255)
                    else:  # vertical teal gradient
                        t = y / N
                        c = (int(16 + 10 * t), int(170 - 50 * t), int(140 - 30 * t))
                    acc[0] += c[0]; acc[1] += c[1]; acc[2] += c[2]; acc[3] += 255
            cnt = ss * ss
            i = (py * n + pxi) * 4
            a = acc[3] // cnt
            if a:
                k = acc[3] // 255
                px[i:i + 4] = bytes((acc[0] // k, acc[1] // k, acc[2] // k, a))
    return bytes(px)


def png(n, rgba):
    raw = b"".join(b"\x00" + rgba[y * n * 4:(y + 1) * n * 4] for y in range(n))

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", n, n, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    os.makedirs(OUT, exist_ok=True)
    sizes = [16, 24, 32, 48, 64, 128, 256]
    imgs = [png(s, draw(s)) for s in sizes]
    header = struct.pack("<HHH", 0, 1, len(sizes))
    offset = 6 + 16 * len(sizes)
    entries = b""
    for s, data in zip(sizes, imgs):
        entries += struct.pack("<BBBBHHII", s % 256, s % 256, 0, 0, 1, 32, len(data), offset)
        offset += len(data)
    with open(os.path.join(OUT, "icon.ico"), "wb") as f:
        f.write(header + entries + b"".join(imgs))
    with open(os.path.join(OUT, "icon.png"), "wb") as f:
        f.write(imgs[-1])
    print("wrote", os.path.join(OUT, "icon.ico"))


if __name__ == "__main__":
    main()
