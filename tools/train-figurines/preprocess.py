"""Bit-identical 32x32 glyph preprocessing matching src/server/books/vision.ts and figurines.ts."""

from __future__ import annotations

import numpy as np

V = 32
CLASSES = ("N", "B", "R", "Q", "K", "OTHER")


def resize_bilinear_exact(img: np.ndarray, w: int = V, h: int = V) -> np.ndarray:
    """Exact port of `vision.ts:resize` (bilinear with Math.round to uint8)."""
    ih, iw = img.shape
    src = img.astype(np.float64, copy=False)

    sx = iw / float(w)
    sy = ih / float(h)

    y_idx = np.arange(h, dtype=np.float64)
    fy = np.maximum(0.0, (y_idx + 0.5) * sy - 0.5)
    y0 = np.minimum(ih - 1, np.floor(fy).astype(np.int32))
    y1 = np.minimum(ih - 1, y0 + 1)
    ty = (fy - y0)[:, None]

    x_idx = np.arange(w, dtype=np.float64)
    fx = np.maximum(0.0, (x_idx + 0.5) * sx - 0.5)
    x0 = np.minimum(iw - 1, np.floor(fx).astype(np.int32))
    x1 = np.minimum(iw - 1, x0 + 1)
    tx = (fx - x0)[None, :]

    a = src[np.ix_(y0, x0)] * (1.0 - tx) + src[np.ix_(y0, x1)] * tx
    c = src[np.ix_(y1, x0)] * (1.0 - tx) + src[np.ix_(y1, x1)] * tx
    val = a * (1.0 - ty) + c * ty
    # Match JS Math.round(x) for non-negative values: floor(x + 0.5)
    return np.clip(np.floor(val + 0.5), 0, 255).astype(np.uint8)


def box_blur_3x3_exact(patch: np.ndarray) -> np.ndarray:
    """Exact port of the 3x3 box blur in `figurines.ts:glyphVec` (truncating to uint8)."""
    h, w = patch.shape
    src = patch.astype(np.int32)
    out = np.empty((h, w), dtype=np.uint8)
    for y in range(h):
        y0 = max(0, y - 1)
        y1 = min(h, y + 2)
        for x in range(w):
            x0 = max(0, x - 1)
            x1 = min(w, x + 2)
            region = src[y0:y1, x0:x1]
            # JS Uint8Array assignment truncates floating point s / n toward zero
            out[y, x] = int(region.sum() // region.size)
    return out


def pad_and_resize(crop: np.ndarray, blurred: bool = False) -> np.ndarray:
    """Pad tight grayscale crop into a white square (matching `glyphVec`) and resize to 32x32 uint8."""
    ch, cw = crop.shape
    if ch == 0 or cw == 0:
        return np.full((V, V), 255, dtype=np.uint8)
    side = max(cw, ch)
    sq = np.full((side, side), 255, dtype=np.uint8)
    ox = (side - cw) >> 1
    oy = (side - ch) >> 1
    sq[oy : oy + ch, ox : ox + cw] = crop
    raw = resize_bilinear_exact(sq, V, V)
    return box_blur_3x3_exact(raw) if blurred else raw


def patch_to_tensor(patch_u8: np.ndarray) -> np.ndarray:
    """Normalize uint8 grayscale [32, 32] -> float32 [1, 32, 32] with paper=0.0, ink=1.0."""
    return ((255.0 - patch_u8.astype(np.float32)) / 255.0)[None, :, :]
