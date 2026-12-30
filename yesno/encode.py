"""Streaming encoders for the editor's transparent full-frame loop formats."""

import struct
import zlib
from io import BytesIO

import numpy as np
from PIL import GifImagePlugin, Image

# Palette index zero is transparent. Keep the original hard-coded accent colors.
ACCENTS = [
    (0, 0, 0),
    (255, 111, 100),
    (196, 57, 17),
    (151, 51, 14),
    (255, 243, 191),
    (167, 99, 44),
    (255, 255, 255),
    (25, 45, 41),
    (81, 182, 39),
    (255, 53, 21),
    (19, 133, 8),
    (191, 39, 14),
    (145, 68, 15),
]


def palette_for(keys):
    hist = np.bincount(keys, minlength=32768)
    colors = ACCENTS.copy()
    for key in np.argsort(-hist, kind="stable")[: 256 - len(colors)]:
        if not hist[key]:
            break
        colors.append(
            ((key >> 10) * 8 + 4, ((key >> 5) & 31) * 8 + 4, (key & 31) * 8 + 4)
        )
    return np.array(colors, dtype=np.int32)


def gif(frames, fps):
    stream = BytesIO()
    cache = np.zeros(32768, dtype=np.uint8)
    for idx, rgba in enumerate(frames):
        pixels = rgba.reshape(-1, 4)
        visible = pixels[:, 3] >= 128
        rgb = pixels[visible, :3]
        keys = (
            ((rgb[:, 0].astype(np.uint16) >> 3) << 10)
            | ((rgb[:, 1].astype(np.uint16) >> 3) << 5)
            | (rgb[:, 2] >> 3)
        )
        if idx == 0:
            colors = palette_for(keys)
            palette = colors.astype(np.uint8).tobytes().ljust(768, b"\0")
        # A bin keeps the nearest palette entry of its first visible pixel.
        missing = cache[keys] == 0
        missing_keys, first = np.unique(keys[missing], return_index=True)
        samples = rgb[missing][first]
        for i in range(0, len(first), 512):
            delta = samples[i : i + 512, None, :] - colors[None, 1:, :]
            distances = np.einsum("ijk,ijk->ij", delta, delta)
            cache[missing_keys[i : i + 512]] = distances.argmin(axis=1) + 1
        indices = np.zeros(len(pixels), dtype=np.uint8)
        indices[visible] = cache[keys]
        img = Image.frombytes("P", rgba.shape[:2][::-1], indices.tobytes())
        img.putpalette(palette)
        if idx == 0:
            header, _ = GifImagePlugin.getheader(
                img, info={"loop": 0, "transparency": 0, "optimize": False}
            )
            stream.writelines(header)
        stream.writelines(
            GifImagePlugin.getdata(
                img, transparency=0, duration=1000 // fps, disposal=2
            )
        )
    stream.write(b";")
    return stream.getvalue()


def png(frames, size, count, rate):
    out = BytesIO()
    out.write(b"\x89PNG\r\n\x1a\n")

    def chunk(tag, data):
        out.write(struct.pack(">I", len(data)))
        out.write(tag)
        out.write(data)
        out.write(struct.pack(">I", zlib.crc32(data, zlib.crc32(tag))))

    chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
    if count > 1:
        chunk(b"acTL", struct.pack(">II", count, 0))
    rows = np.empty((size, 1 + size * 4), np.uint8)
    rows[:, 0] = 1  # PNG Sub filter on four-byte RGBA pixels
    sequence = 0
    for i, frame in enumerate(frames):
        if count > 1:
            chunk(
                b"fcTL",
                struct.pack(">IIIIIHHBB", sequence, size, size, 0, 0, 1, rate, 0, 0),
            )
            sequence += 1
        rows[:, 1:5] = frame[:, 0, :]
        rows[:, 5:] = (frame[:, 1:] - frame[:, :-1]).reshape(size, -1)
        data = zlib.compress(rows)
        if i:
            chunk(b"fdAT", struct.pack(">I", sequence) + data)
            sequence += 1
        else:
            chunk(b"IDAT", data)
    chunk(b"IEND", b"")
    return out.getvalue()
