"""Font-disjoint dataset builder with realistic scan/print augmentations for FigurineNet."""

from __future__ import annotations

import io
import os
import random
from dataclasses import dataclass
from typing import Sequence

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import binary_dilation, binary_erosion

from preprocess import CLASSES, pad_and_resize, patch_to_tensor
from procedural import render_procedural_piece, render_synthetic_noise

# Verified character mappings per open-license chess font family.
# Tuple format: (relative_path_under_data_root, family_id, piece_chars_dict, pawn_chars)
MERIDA_MAP = {"N": "nm", "B": "bv", "R": "rt", "Q": "qw", "K": "kl"}
ALPHA_MAP = {"N": "hj", "B": "bn", "R": "rt", "Q": "qw", "K": "kl"}
STD_MAP = {"N": "Nn", "B": "Bb", "R": "Rr", "Q": "Qq", "K": "Kk"}
ISTT_MAP = {"N": "CD", "B": "EF", "R": "GH", "Q": "IJ", "K": "KL"}
ALPHA2_MAP = {"N": "kM", "B": "jJ", "R": "lW", "Q": "mT", "K": "nN"}
PLAIN_MAP = {"N": "nm", "B": "b", "R": "r", "Q": "qt", "K": "kl"}
UNICODE_MAP = {
    "N": "\u2658\u265e",
    "B": "\u2657\u265d",
    "R": "\u2656\u265c",
    "Q": "\u2655\u265b",
    "K": "\u2654\u265a",
}

FIG_FONT_SPECS: list[tuple[str, str, dict[str, str], str]] = [
    ("chess-fonts/ttf/merida.ttf", "merida", MERIDA_MAP, "po"),
    ("chess-fonts/ttf/alpha.ttf", "alpha", ALPHA_MAP, "po"),
    ("chess-fonts/otf/ChessAlpha2.otf", "alpha2", ALPHA2_MAP, ""),
    ("chess-fonts/ttf/aventurer.ttf", "aventurer", MERIDA_MAP, "po"),
    ("chess-fonts/ttf/berlin.ttf", "berlin", ALPHA_MAP, "po"),
    ("chess-fonts/otf/ChessPiece.otf", "berlin", ALPHA_MAP, "po"),
    ("chess-fonts/ttf/case.ttf", "case", MERIDA_MAP, "po"),
    ("chess-fonts/ttf/cheq.ttf", "cheq", ALPHA_MAP, "po"),
    ("chess-fonts/ttf/chess7.ttf", "chess7", MERIDA_MAP, "po"),
    ("chess-fonts/ttf/chsplain.ttf", "chsplain", PLAIN_MAP, "po"),
    ("chess-fonts/otf/ChessCondal.otf", "condal", MERIDA_MAP, "po"),
    ("chess-fonts/otf/ChessHarlequin.otf", "harlequin", MERIDA_MAP, "po"),
    ("chess-fonts/ttf/hastings.ttf", "hastings", STD_MAP, "Pp"),
    ("chess-fonts/ttf/IS-TT-01.TTF", "is_tt", ISTT_MAP, "AB"),
    ("chess-fonts/ttf/IS-TT-02.TTF", "is_tt", ISTT_MAP, "AB"),
    ("chess-fonts/ttf/IS-TT-03.TTF", "is_tt", ISTT_MAP, "AB"),
    ("chess-fonts/ttf/kingdom.ttf", "kingdom", MERIDA_MAP, "po"),
    ("chess-fonts/ttf/leipzig.ttf", "leipzig", MERIDA_MAP, "po"),
    ("chess-fonts/ttf/lucefont.ttf", "lucefont", MERIDA_MAP, "po"),
    ("chess-fonts/ttf/mark.ttf", "mark", MERIDA_MAP, "po"),
    ("chess-fonts/ttf/marroquin.ttf", "marroquin", MERIDA_MAP, "po"),
    ("chess-fonts/ttf/maya.ttf", "maya", MERIDA_MAP, "po"),
    ("chess-fonts/ttf/motif.ttf", "motif", MERIDA_MAP, "po"),
    ("chess-fonts/ttf/std.ttf", "std", STD_MAP, "Pp"),
    ("chess-fonts/ttf/usual.ttf", "usual", MERIDA_MAP, "po"),
    ("unicode-fonts/NotoSansSymbols2-Regular.ttf", "notosym", UNICODE_MAP, "\u2659\u265f"),
    ("unicode-fonts/DejaVuSans.ttf", "dejavu", UNICODE_MAP, "\u2659\u265f"),
    ("unicode-fonts/DejaVuSans-Bold.ttf", "dejavu", UNICODE_MAP, "\u2659\u265f"),
    (r"C:\Windows\Fonts\seguisym.ttf", "seguisym", UNICODE_MAP, "\u2659\u265f"),
]

# Held-out figurine families (~23% of real families) strictly excluded from training
VAL_FIG_FAMILIES = frozenset({"leipzig", "case", "kingdom", "cheq", "condal", "notosym"})

TRAIN_TEXT_FONTS = [
    r"C:\Windows\Fonts\arial.ttf",
    r"C:\Windows\Fonts\arialbd.ttf",
    r"C:\Windows\Fonts\ariali.ttf",
    r"C:\Windows\Fonts\arialbi.ttf",
    r"C:\Windows\Fonts\ARIALN.TTF",
    r"C:\Windows\Fonts\ARIALNB.TTF",
    r"C:\Windows\Fonts\times.ttf",
    r"C:\Windows\Fonts\timesbd.ttf",
    r"C:\Windows\Fonts\timesi.ttf",
    r"C:\Windows\Fonts\timesbi.ttf",
    r"C:\Windows\Fonts\calibri.ttf",
    r"C:\Windows\Fonts\calibrib.ttf",
    r"C:\Windows\Fonts\calibrii.ttf",
    r"C:\Windows\Fonts\cambriab.ttf",
    r"C:\Windows\Fonts\cambriai.ttf",
    r"C:\Windows\Fonts\cambriaz.ttf",
    r"C:\Windows\Fonts\verdana.ttf",
    r"C:\Windows\Fonts\verdanab.ttf",
    r"C:\Windows\Fonts\verdanai.ttf",
    r"C:\Windows\Fonts\segoeui.ttf",
    r"C:\Windows\Fonts\segoeuib.ttf",
    r"C:\Windows\Fonts\segoeuii.ttf",
    r"C:\Windows\Fonts\consola.ttf",
    r"C:\Windows\Fonts\consolab.ttf",
    r"C:\Windows\Fonts\trebuc.ttf",
    r"C:\Windows\Fonts\trebucbd.ttf",
    r"C:\Windows\Fonts\CENTURY.TTF",
    r"C:\Windows\Fonts\CENTAUR.TTF",
]

VAL_TEXT_FONTS = [
    r"C:\Windows\Fonts\georgia.ttf",
    r"C:\Windows\Fonts\georgiab.ttf",
    r"C:\Windows\Fonts\georgiai.ttf",
    r"C:\Windows\Fonts\georgiaz.ttf",
    r"C:\Windows\Fonts\tahoma.ttf",
    r"C:\Windows\Fonts\tahomabd.ttf",
    r"C:\Windows\Fonts\pala.ttf",
    r"C:\Windows\Fonts\palab.ttf",
    r"C:\Windows\Fonts\palai.ttf",
    r"C:\Windows\Fonts\cour.ttf",
    r"C:\Windows\Fonts\courbd.ttf",
    r"C:\Windows\Fonts\BOOKOS.TTF",
    r"C:\Windows\Fonts\BOOKOSB.TTF",
]

CJK_FONTS = [
    r"C:\Windows\Fonts\malgun.ttf",
    r"C:\Windows\Fonts\malgunbd.ttf",
    r"C:\Windows\Fonts\ARIALUNI.TTF",
    r"C:\Windows\Fonts\simsunb.ttf",
]

ALGEBRAIC_LETTERS = list("KQRBN")
OTHER_UPPER = list("ACDEFGHIJLMOPSTUVWXYZ")
LOWER_CHARS = list("abcdefghijklmnopqrstuvwxyz")
DIGITS = list("0123456789")
PUNCT_SYMS = list("!?+-=().,;:'\"[]/±∓∞†‡#…•●")
GLUED_PAIRS = [
    "ax", "bx", "cx", "dx", "ex", "fx", "gx", "hx",
    "14", "18", "23", "10", "12", "20", "35", "41",
    "Bc", "Nh", "Rf", "Qd", "Kb", "Ng", "Re", "Bf", "Qc", "Kf",
    "c7", "d5", "f3", "e4", "g6", "h8", "a3", "b5",
    "1.", "2.", "3.", "8.", "..", "0-", "O-", "(B", "(N", "(R", "(Q", "(K",
    "=Q", "xB", "xd", "xe", "in", "on", "to", "of", "as", "at", "or", "is",
    "ab", "cd", "ef", "gh", "de", "fg",
]
CJK_CHARS = list("王主出土干平千午牛盒香串人口大中小山川木火水金月日白黑")
ISTT_SYMBOLS = list("MNOPQRSTUVWXYZabcdefghijklmnpqrstuvwxyz!\"#$%&'()*+,-./:;")


@dataclass
class GlyphTemplate:
    img: np.ndarray  # clean tight-cropped grayscale [h, w] uint8
    label: int       # index into CLASSES
    family: str
    is_latin_piece: bool = False  # True for Latin K/Q/R/B/N in OTHER


def _tight_crop_ink(arr: np.ndarray, thr: int = 240) -> np.ndarray | None:
    ys, xs = np.where(arr < thr)
    if ys.size < 4:
        return None
    return arr[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1]


def _render_text_glyph(font_path: str, text: str, font_size: int) -> np.ndarray | None:
    try:
        ft = ImageFont.truetype(font_path, font_size)
    except Exception:
        return None
    canvas = max(96, font_size * 3)
    img = Image.new("L", (canvas, canvas), 255)
    d = ImageDraw.Draw(img)
    try:
        d.text((canvas // 4, canvas // 4), text, font=ft, fill=0)
    except Exception:
        return None
    return _tight_crop_ink(np.array(img, dtype=np.uint8), thr=245)


def load_font_templates(data_root: str, split: str) -> tuple[list[GlyphTemplate], list[str], list[str]]:
    """Load clean base templates for figurines + pawns, plus text/CJK font paths for `split` ('train'|'val')."""
    assert split in ("train", "val")
    templates: list[GlyphTemplate] = []
    pawn_templates: list[GlyphTemplate] = []
    istt_font_paths: list[str] = []

    for rel, fam, pmap, pawns in FIG_FONT_SPECS:
        in_val = fam in VAL_FIG_FAMILIES
        if (split == "val") != in_val:
            continue
        fp = rel if os.path.isabs(rel) else os.path.join(data_root, rel)
        if not os.path.exists(fp):
            continue
        if fam == "is_tt":
            istt_font_paths.append(fp)
        for piece, chars in pmap.items():
            cls_idx = CLASSES.index(piece)
            for idx_c, ch in enumerate(chars):
                crop = _render_text_glyph(fp, ch, 84)
                if crop is None:
                    continue
                # Sanity check: ignore empty/box tofu glyphs with extreme aspect ratio
                h, w = crop.shape
                if h < 12 or w < 8 or w / h > 2.2 or h / w > 2.8:
                    continue
                templates.append(GlyphTemplate(crop, cls_idx, fam))
                # White (hollow) glyphs are more common in printed FAN than solid black glyphs -> weight ~2x
                if idx_c == 0:
                    templates.append(GlyphTemplate(crop, cls_idx, fam))
        for ch in pawns:
            crop = _render_text_glyph(fp, ch, 84)
            if crop is not None:
                pawn_templates.append(GlyphTemplate(crop, CLASSES.index("OTHER"), f"{fam}_pawn"))

    extra_u_train = [
        os.path.join(data_root, "unicode-fonts", "DejaVuSans.ttf"),
        os.path.join(data_root, "unicode-fonts", "DejaVuSerif.ttf"),
        os.path.join(data_root, "unicode-fonts", "FreeSans.ttf"),
    ]
    text_fonts = [f for f in (TRAIN_TEXT_FONTS + extra_u_train if split == "train" else VAL_TEXT_FONTS) if os.path.exists(f)]
    cjk_fonts = [f for f in CJK_FONTS if os.path.exists(f)]
    # Attach pawns to templates list with a distinct tag via return? Better return pawns inside templates or separately
    return templates + pawn_templates, text_fonts, cjk_fonts


def _ink_threshold(arr: np.ndarray) -> float:
    """Port of figurines.ts:inkThreshold."""
    lo = float(np.quantile(arr, 0.02))
    hi = float(np.quantile(arr, 0.90))
    return -1.0 if hi - lo < 50.0 else (lo + hi) * 0.5


def augment_glyph(
    crop: np.ndarray,
    rng: random.Random,
    np_rng: np.random.Generator,
    is_figurine: bool,
    blurred: bool = False,
) -> np.ndarray:
    """Apply realistic scan/print degradations and run bit-identical 32x32 preprocessing."""
    h, w = crop.shape
    # 1) Pad onto working canvas so rotation/blur/morphology never hit border
    pad = max(12, max(h, w) // 3)
    work = np.full((h + 2 * pad, w + 2 * pad), 255, dtype=np.uint8)
    work[pad : pad + h, pad : pad + w] = crop

    # 2) Aspect ratio / scale jitter + simulate scan DPI (target glyph height 14..58 px)
    target_h = rng.randint(15, 56)
    aspect_jitter = rng.uniform(0.84, 1.18)
    scale = target_h / max(1.0, float(h))
    nw = max(8, int(round(work.shape[1] * scale * aspect_jitter)))
    nh = max(8, int(round(work.shape[0] * scale)))
    pil = Image.fromarray(work, mode="L").resize((nw, nh), Image.Resampling.BILINEAR)

    # 3) Slight rotation (±6°)
    angle = rng.uniform(-6.0, 6.0)
    if abs(angle) > 0.4:
        pil = pil.rotate(angle, resample=Image.Resampling.BILINEAR, fillcolor=255)

    # 4) Morphological ink bleed (bold/thick) or erosion (thin/broken hairlines)
    arr = np.array(pil, dtype=np.uint8)
    morph_r = rng.random()
    if morph_r < 0.28:
        # Dilate ink (dark pixels grow)
        mask = arr < 180
        iters = 1 if target_h < 34 else rng.choice([1, 2])
        mask = binary_dilation(mask, iterations=iters)
        arr = np.where(mask, np.minimum(arr, rng.randint(0, 45)), arr).astype(np.uint8)
    elif morph_r < 0.44 and target_h >= 24:
        # Erode ink slightly (thin ink / broken fine lines) only when glyph is large enough
        mask = arr < 180
        eroded = binary_erosion(mask, iterations=1)
        if eroded.sum() >= max(16, int(mask.sum() * 0.38)):
            arr = np.where(eroded, arr, np.maximum(arr, rng.randint(215, 255))).astype(np.uint8)

    # 5) Gaussian/box blur (scan optics / low-res resampling)
    if rng.random() < 0.50:
        max_r = min(1.15, max(0.45, target_h / 28.0))
        pil = Image.fromarray(arr, mode="L").filter(ImageFilter.GaussianBlur(radius=rng.uniform(0.25, max_r)))
        arr = np.array(pil, dtype=np.uint8)

    # 6) Paper gray level + ink contrast + gamma jitter
    paper = rng.uniform(208.0, 255.0)
    ink = rng.uniform(0.0, 90.0)
    gamma = rng.uniform(0.75, 1.35)
    norm = np.clip(arr.astype(np.float32) / 255.0, 0.0, 1.0) ** gamma
    arr = np.clip(ink + norm * (paper - ink), 0, 255).astype(np.uint8)

    # 7) Optional 1-bit scan binarization
    if rng.random() < 0.14:
        t = rng.uniform(110.0, 180.0)
        arr = np.where(arr < t, rng.randint(0, 35), rng.randint(235, 255)).astype(np.uint8)

    # 8) Optional JPEG compression artifacts
    if rng.random() < 0.30:
        buf = io.BytesIO()
        Image.fromarray(arr, mode="L").save(buf, format="JPEG", quality=rng.randint(25, 85))
        buf.seek(0)
        arr = np.array(Image.open(buf).convert("L"), dtype=np.uint8)

    # 9) Tight ink bounding box matching figurines.ts:components (before adding isolated background specks)
    thr = _ink_threshold(arr)
    if thr < 0:
        thr = 220.0
    ys, xs = np.where(arr < thr)
    if ys.size < 4:
        ys, xs = np.where(arr < 245)
    if ys.size < 4:
        return pad_and_resize(crop, blurred=blurred)
    y0, y1 = int(ys.min()), int(ys.max())
    x0, x1 = int(xs.min()), int(xs.max())

    # Random slight edge clipping or margin jitter
    ah, aw = arr.shape
    if rng.random() < (0.12 if is_figurine else 0.25):
        bh = y1 - y0 + 1
        bw = x1 - x0 + 1
        max_clip_h = max(1, int(bh * (0.07 if is_figurine else 0.28)))
        max_clip_w = max(1, int(bw * (0.07 if is_figurine else 0.28)))
        side = rng.choice(["l", "r", "t", "b"])
        if side == "l":
            x0 = min(x1 - 2, x0 + rng.randint(1, max_clip_w))
        elif side == "r":
            x1 = max(x0 + 2, x1 - rng.randint(1, max_clip_w))
        elif side == "t":
            y0 = min(y1 - 2, y0 + rng.randint(1, max_clip_h))
        else:
            y1 = max(y0 + 2, y1 - rng.randint(1, max_clip_h))
    else:
        x0 = max(0, x0 - rng.randint(0, 1))
        y0 = max(0, y0 - rng.randint(0, 1))
        x1 = min(aw - 1, x1 + rng.randint(0, 1))
        y1 = min(ah - 1, y1 + rng.randint(0, 1))

    tight = arr[y0 : y1 + 1, x0 : x1 + 1].copy()

    # 10) Salt-and-pepper / Gaussian sensor noise inside the cropped glyph patch
    if rng.random() < 0.35:
        noise = np_rng.normal(0.0, rng.uniform(2.0, 9.0), size=tight.shape)
        tight = np.clip(tight.astype(np.float32) + noise, 0, 255).astype(np.uint8)
    if rng.random() < 0.14:
        sp = np_rng.random(tight.shape)
        tight = np.where(sp < 0.006, rng.randint(0, 60), np.where(sp > 0.994, 255, tight)).astype(np.uint8)

    return pad_and_resize(tight, blurred=blurred)


def _sample_other_crop(
    rng: random.Random,
    text_fonts: Sequence[str],
    cjk_fonts: Sequence[str],
    pawn_templates: Sequence[GlyphTemplate],
    istt_fonts: Sequence[str],
) -> tuple[np.ndarray, bool]:
    """Generate one hard negative crop for OTHER. Returns (crop, is_latin_piece_letter)."""
    r = rng.random()
    # 35%: Latin uppercase K/Q/R/B/N (highest priority hard negative!)
    if r < 0.35 and text_fonts:
        ch = rng.choice(ALGEBRAIC_LETTERS)
        fp = rng.choice(text_fonts)
        crop = _render_text_glyph(fp, ch, rng.randint(48, 84))
        if crop is not None:
            return crop, True
    # 20%: Other uppercase A-Z, lowercase a-z (heavy on a-h, x), digits 0-9
    elif r < 0.55 and text_fonts:
        sub = rng.random()
        if sub < 0.35:
            ch = rng.choice(OTHER_UPPER)
        elif sub < 0.72:
            ch = rng.choice(list("abcdefghx") * 2 + LOWER_CHARS)
        else:
            ch = rng.choice(DIGITS)
        fp = rng.choice(text_fonts)
        crop = _render_text_glyph(fp, ch, rng.randint(48, 84))
        if crop is not None:
            return crop, False
    # 16%: Glued pairs / bigrams
    elif r < 0.71 and text_fonts:
        pair = rng.choice(GLUED_PAIRS)
        fp = rng.choice(text_fonts)
        crop = _render_text_glyph(fp, pair, rng.randint(48, 84))
        if crop is not None:
            return crop, False
    # 12%: Punctuation & chess evaluation symbols
    elif r < 0.83:
        if istt_fonts and rng.random() < 0.45:
            crop = _render_text_glyph(rng.choice(istt_fonts), rng.choice(ISTT_SYMBOLS), rng.randint(56, 84))
            if crop is not None:
                return crop, False
        if text_fonts:
            crop = _render_text_glyph(rng.choice(text_fonts), rng.choice(PUNCT_SYMS), rng.randint(56, 84))
            if crop is not None:
                return crop, False
    # 7%: Pawn figurines (must be OTHER, not B/N/K/Q/R)
    elif r < 0.90 and pawn_templates:
        return rng.choice(pawn_templates).img, False
    # 5%: CJK characters
    elif r < 0.95 and cjk_fonts:
        crop = _render_text_glyph(rng.choice(cjk_fonts), rng.choice(CJK_CHARS), rng.randint(52, 84))
        if crop is not None:
            return crop, False
    # 5%: Synthetic noise/lines/blobs/fragments
    return render_synthetic_noise(rng, size=64), False


def build_split_arrays(
    data_root: str,
    split: str,
    samples_per_piece: int,
    other_multiplier: float = 2.5,
    blurred: bool = False,
    seed: int = 42,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Generate `(X_float32 [N,1,32,32], y_int64 [N], is_latin_piece_bool [N])` for train or val."""
    rng = random.Random(seed)
    np_rng = np.random.default_rng(seed)

    all_templates, text_fonts, cjk_fonts = load_font_templates(data_root, split)
    by_class: dict[int, list[GlyphTemplate]] = {i: [] for i in range(5)}
    pawn_templates: list[GlyphTemplate] = []
    for t in all_templates:
        if t.label < 5:
            by_class[t.label].append(t)
        else:
            pawn_templates.append(t)

    istt_fonts = [
        os.path.join(data_root, "chess-fonts", "ttf", fn)
        for fn in ("IS-TT-01.TTF", "IS-TT-02.TTF", "IS-TT-03.TTF")
        if os.path.exists(os.path.join(data_root, "chess-fonts", "ttf", fn))
    ] if split == "train" else []

    n_other = int(round(samples_per_piece * other_multiplier))
    total = 5 * samples_per_piece + n_other
    X = np.empty((total, 1, 32, 32), dtype=np.float32)
    y = np.empty((total,), dtype=np.int64)
    latin_flag = np.zeros((total,), dtype=np.bool_)

    idx = 0
    # Positive figurine classes N, B, R, Q, K
    for cls_idx in range(5):
        piece = CLASSES[cls_idx]
        pool = by_class[cls_idx]
        for _ in range(samples_per_piece):
            # In train: 75% open-license real fonts + 25% parametric procedural figurines
            # In val: 100% held-out unseen real fonts!
            if split == "train" and (not pool or rng.random() < 0.25):
                raw_img = render_procedural_piece(piece, rng, size=96)
                crop = _tight_crop_ink(raw_img, thr=245)
                if crop is None:
                    crop = rng.choice(pool).img
            else:
                crop = rng.choice(pool).img
            patch = augment_glyph(crop, rng, np_rng, is_figurine=True, blurred=blurred)
            X[idx] = patch_to_tensor(patch)
            y[idx] = cls_idx
            idx += 1

    # Negative OTHER class
    other_idx = CLASSES.index("OTHER")
    for _ in range(n_other):
        crop, is_lat = _sample_other_crop(rng, text_fonts, cjk_fonts, pawn_templates, istt_fonts)
        patch = augment_glyph(crop, rng, np_rng, is_figurine=False, blurred=blurred)
        X[idx] = patch_to_tensor(patch)
        y[idx] = other_idx
        latin_flag[idx] = is_lat
        idx += 1

    # Shuffle deterministically
    perm = np_rng.permutation(total)
    return X[perm], y[perm], latin_flag[perm]
