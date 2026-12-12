"""Minimal stdlib-only stand-in for the small subset of PIL used by main.py.

Provides Image (new / alpha_composite / convert / save) and ImageDraw
(rectangle, ellipse, arc, line, polygon, rounded_rectangle) over an RGB
raster held in a bytearray, plus a hand-rolled PNG encoder (zlib).
"""
import math
import struct
import zlib


class _Px:
    """A raster: W x H, 3 bytes/px, plus an optional alpha channel flag."""

    def __init__(self, w, h, mode, color):
        self.w = w
        self.h = h
        self.mode = mode
        n = 4 if mode == "RGBA" else 3
        if isinstance(color, (tuple, list)):
            c = tuple(color)
        else:
            c = (color, color, color)
        if len(c) < n:
            c = c + (255,) * (n - len(c))
        self.data = bytearray(bytes(c[:n]) * (w * h))

    def get_px(self, x, y):
        n = 4 if self.mode == "RGBA" else 3
        i = (y * self.w + x) * n
        return tuple(self.data[i:i + n])

    def set_px(self, x, y, rgba):
        n = 4 if self.mode == "RGBA" else 3
        if x < 0 or y < 0 or x >= self.w or y >= self.h:
            return
        i = (y * self.w + x) * n
        self.data[i:i + n] = bytes(rgba[:n])

    def blend_px(self, x, y, rgba):
        """Alpha-blend an RGBA color onto the pixel."""
        if x < 0 or y < 0 or x >= self.w or y >= self.h:
            return
        n = 4 if self.mode == "RGBA" else 3
        i = (y * self.w + x) * n
        a = rgba[3] / 255.0
        if self.mode == "RGBA":
            da = self.data[i + 3] / 255.0
            oa = a + da * (1 - a)
            for k in range(3):
                self.data[i + k] = int(rgba[k] * a + self.data[i + k] * da * (1 - a) / (oa or 1))
            self.data[i + 3] = int(oa * 255)
        else:
            for k in range(3):
                self.data[i + k] = int(rgba[k] * a + self.data[i + k] * (1 - a))


class Image:
    def __init__(self, px):
        self._px = px

    @classmethod
    def new(cls, mode, size, color=0):
        w, h = size
        return cls(_Px(w, h, mode, color))

    @property
    def width(self):
        return self._px.w

    @property
    def height(self):
        return self._px.h

    @property
    def mode(self):
        return self._px.mode

    def convert(self, mode):
        src = self._px
        out = _Px(src.w, src.h, mode, (0, 0, 0, 0) if mode == "RGBA" else (0, 0, 0))
        n_out = 4 if mode == "RGBA" else 3
        n_in = 4 if src.mode == "RGBA" else 3
        for i in range(src.w * src.h):
            si = i * n_in
            di = i * n_out
            out.data[di:di + min(n_in, n_out)] = src.data[si:si + min(n_in, n_out)]
            if n_out == 4 and n_in == 3:
                out.data[di + 3] = 255
        return Image(out)

    @classmethod
    def alpha_composite(cls, base, overlay):
        bp = base._px
        op = overlay._px
        for y in range(bp.h):
            for x in range(bp.w):
                a = op.get_px(x, y)
                if a[3]:
                    bp.blend_px(x, y, a)
        return Image(bp)

    def save(self, path, format=None, optimize=True):
        if self._px.mode != "RGB":
            self = self.convert("RGB")
        px = self._px
        raw = bytearray()
        stride = px.w * 3
        for y in range(px.h):
            raw.append(0)  # filter type 0
            raw += px.data[y * stride:(y + 1) * stride]
        def chunk(tag, payload):
            c = struct.pack(">I", len(payload)) + tag + payload
            c += struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF)
            return c
        ihdr = struct.pack(">IIBBBBB", px.w, px.h, 8, 2, 0, 0, 0)
        png = (b"\x89PNG\r\n\x1a\n"
               + chunk(b"IHDR", ihdr)
               + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
               + chunk(b"IEND", b""))
        with open(path, "wb") as f:
            f.write(png)


def _clip(v, lo, hi):
    return max(lo, min(hi, v))


class ImageDraw:
    def __init__(self, im):
        self.im = im._px

    def _color(self, c):
        if isinstance(c, (tuple, list)):
            return tuple(c)
        return (c, c, c, 255)

    def rectangle(self, box, fill=None, outline=None, width=1):
        x1, y1, x2, y2 = box
        col = self._color(fill) if fill is not None else None
        if col:
            for y in range(_clip(int(y1), 0, self.im.h), _clip(int(y2) + 1, 0, self.im.h)):
                for x in range(_clip(int(x1), 0, self.im.w), _clip(int(x2) + 1, 0, self.im.w)):
                    self.im.blend_px(x, y, col)
        if outline is not None:
            ocol = self._color(outline)
            w = max(1, int(width))
            for k in range(w):
                for x in range(int(x1), int(x2) + 1):
                    self.im.blend_px(x, int(y1) + k, ocol)
                    self.im.blend_px(x, int(y2) - k, ocol)
                for y in range(int(y1), int(y2) + 1):
                    self.im.blend_px(int(x1) + k, y, ocol)
                    self.im.blend_px(int(x2) - k, y, ocol)

    def ellipse(self, box, fill=None, outline=None, width=1):
        x1, y1, x2, y2 = box
        cx, cy = (x1 + x2) / 2.0, (y1 + y2) / 2.0
        rx, ry = max((x2 - x1) / 2.0, 0.5), max((y2 - y1) / 2.0, 0.5)
        col = self._color(fill) if fill is not None else None
        if col:
            for y in range(_clip(int(cy - ry), 0, self.im.h), _clip(int(cy + ry) + 2, 0, self.im.h)):
                dy = (y + 0.5 - cy) / ry
                if abs(dy) > 1:
                    continue
                half = rx * math.sqrt(max(0.0, 1 - dy * dy))
                for x in range(_clip(int(cx - half), 0, self.im.w), _clip(int(cx + half) + 1, 0, self.im.w)):
                    self.im.blend_px(x, y, col)
        if outline is not None:
            ocol = self._color(outline)
            w = max(1, int(width))
            steps = max(int(4 * (rx + ry)), 64)
            for i in range(steps):
                t = 2 * math.pi * i / steps
                for k in range(w):
                    rr_x = rx - k + 0.5
                    rr_y = ry - k + 0.5
                    x = int(cx + rr_x * math.cos(t))
                    y = int(cy + rr_y * math.sin(t))
                    self.im.blend_px(x, y, ocol)

    def arc(self, box, start=0, end=360, fill=None, width=1):
        x1, y1, x2, y2 = box
        cx, cy = (x1 + x2) / 2.0, (y1 + y2) / 2.0
        rx, ry = max((x2 - x1) / 2.0, 0.5), max((y2 - y1) / 2.0, 0.5)
        ocol = self._color(fill)
        span = end - start
        steps = max(int(abs(span) * max(rx, ry) / 4), 32)
        for i in range(steps + 1):
            t = math.radians(start + span * i / steps)
            for k in range(max(1, int(width))):
                rr_x = rx - k + 0.5
                rr_y = ry - k + 0.5
                x = int(cx + rr_x * math.cos(t))
                y = int(cy + rr_y * math.sin(t))
                self.im.blend_px(x, y, ocol)

    def line(self, pts, fill=None, width=1):
        ocol = self._color(fill)
        w = max(1, int(width))
        if len(pts) == 2 and all(isinstance(p, (tuple, list)) for p in pts):
            (x1, y1), (x2, y2) = pts
        else:
            x1, y1, x2, y2 = pts[0], pts[1], pts[2], pts[3]
        steps = max(int(max(abs(x2 - x1), abs(y2 - y1)) * 2), 1)
        for i in range(steps + 1):
            t = i / steps
            x = x1 + (x2 - x1) * t
            y = y1 + (y2 - y1) * t
            for dx in range(w):
                for dy in range(w):
                    self.im.blend_px(int(x) + dx, int(y) + dy, ocol)

    def polygon(self, pts, fill=None, outline=None, width=1):
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        col = self._color(fill) if fill is not None else None
        if col:
            for y in range(_clip(int(min(ys)), 0, self.im.h), _clip(int(max(ys)) + 1, 0, self.im.h)):
                nodes = []
                n = len(pts)
                for i in range(n):
                    x1, y1 = pts[i]
                    x2, y2 = pts[(i + 1) % n]
                    if (y1 <= y < y2) or (y2 <= y < y1):
                        nodes.append(x1 + (y - y1) / (y2 - y1) * (x2 - x1))
                nodes.sort()
                for i in range(0, len(nodes) - 1, 2):
                    for x in range(_clip(int(nodes[i]), 0, self.im.w),
                                   _clip(int(nodes[i + 1]) + 1, 0, self.im.w)):
                        self.im.blend_px(x, y, col)
        if outline is not None:
            ocol = self._color(outline)
            n = len(pts)
            for i in range(n):
                self.line([pts[i], pts[(i + 1) % n]], fill=ocol, width=width)

    def rounded_rectangle(self, box, radius=0, fill=None, outline=None, width=1):
        x1, y1, x2, y2 = box
        r = min(radius, (x2 - x1) / 2.0, (y2 - y1) / 2.0)
        self.rectangle([x1 + r, y1, x2 - r, y2], fill=fill)
        self.rectangle([x1, y1 + r, x2, y2 - r], fill=fill)
        for (bx, by, s, e) in (
            (x1, y1, 180, 270), (x2 - 2 * r, y1, 270, 360),
            (x1, y2 - 2 * r, 90, 180), (x2 - 2 * r, y2 - 2 * r, 0, 90),
        ):
            self.ellipse([bx, by, bx + 2 * r, by + 2 * r], fill=fill)
        if outline is not None:
            ocol = self._color(outline)
            for (bx, by, s, e) in (
                (x1, y1, 180, 270), (x2 - 2 * r, y1, 270, 360),
                (x1, y2 - 2 * r, 90, 180), (x2 - 2 * r, y2 - 2 * r, 0, 90),
            ):
                self.arc([bx, by, bx + 2 * r, by + 2 * r], start=s, end=e, fill=ocol, width=width)
            self.line([(x1 + r, y1), (x2 - r, y1)], fill=ocol, width=width)
            self.line([(x1 + r, y2), (x2 - r, y2)], fill=ocol, width=width)
            self.line([(x1, y1 + r), (x1, y2 - r)], fill=ocol, width=width)
            self.line([(x2, y1 + r), (x2, y2 - r)], fill=ocol, width=width)

ImageDraw.Draw = ImageDraw  # PIL-style factory: ImageDraw.Draw(im) -> ImageDraw(im)
