from __future__ import annotations

import argparse
import math
import subprocess
import textwrap
import wave
from pathlib import Path

import imageio.v2 as imageio
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parents[1]
IMG_DIR = ROOT / "images"
PREVIEW_DIR = ROOT / "promo_preview"
OUTPUT_DIR = ROOT / "promo_output"

WIDTH = 1920
HEIGHT = 1080
FPS = 24
MASTER_SECONDS = 60
SAMPLE_RATE = 44_100

BG = (7, 10, 16)
PANEL = (13, 17, 24, 222)
PANEL_SOFT = (10, 13, 19, 175)
TEXT = (245, 247, 250)
MUTED = (182, 190, 204)
SOFT_MUTED = (140, 150, 167)
ORANGE = (255, 113, 34)
AMBER = (255, 183, 71)

SOURCE_VIDEOS = {
    "practice": Path(r"C:\Users\gforc\Downloads\ElevenLabs_video_seedance-2-0_A beginner s..._2026-04-21T08_32_40.mp4"),
    "ui": Path(r"C:\Users\gforc\Downloads\ElevenLabs_video_veo-3-1-fast_Visual Promp..._2026-04-21T07_53_06.mp4"),
    "controller": Path(r"C:\Users\gforc\Downloads\ElevenLabs_video_veo-3-1-fast_Aerial drone..._2026-04-21T07_24_12.mp4"),
    "crowd": Path(r"C:\Users\gforc\Downloads\ElevenLabs_video_veo-3-1-fast_Aerial drone..._2026-04-21T06_21_19.mp4"),
}

IMAGE_SOURCES = {
    "hero": IMG_DIR / "hero-dj.jpg",
    "student": IMG_DIR / "student-practice.jpg",
    "app": IMG_DIR / "app-mockup.jpg",
    "controller": IMG_DIR / "controller-closeup.jpg",
    "headphones": IMG_DIR / "headphones.jpg",
    "logo": IMG_DIR / "gr8t-sphere-logo.png",
}

PREVIEW_SCENES = [
    {
        "name": "frame_01",
        "shot": "Hook",
        "source": ("video", "practice", 0.0),
        "title": "LEARN TO DJ. GET COACHED WHILE YOU PLAY.",
        "subline": "GR8T Practice Companion + DJ Certificate",
        "support": "Real-time AI coaching inside a structured pathway.",
        "layout": "left_hero",
        "accent_pill": "COURSE + APP BUNDLE",
        "x_focus": 0.54,
        "zoom": 1.02,
    },
    {
        "name": "frame_02",
        "shot": "Problem",
        "source": ("video", "ui", 0.0),
        "title": "PRACTISING ALONE MAKES BAD HABITS FEEL NORMAL.",
        "subline": "Delayed feedback slows progress and kills confidence.",
        "support": None,
        "layout": "problem",
        "accent_pill": "THE PROBLEM",
        "x_focus": 0.52,
        "zoom": 1.02,
    },
    {
        "name": "frame_03",
        "shot": "App Proof",
        "source": ("video", "ui", 4.57),
        "title": "THE APP COACHES YOU WHILE YOU MIX.",
        "subline": "Live prompts and proof moments turn passive study into guided practice.",
        "support": None,
        "layout": "app_proof",
        "accent_pill": "APP PROOF",
        "proof_text": "72% of beginners quit in year one without structure.",
        "x_focus": 0.54,
        "zoom": 1.04,
    },
    {
        "name": "frame_04",
        "shot": "Workflow",
        "source": ("video", "controller", 4.57),
        "title": "12 LESSONS. ONE CLEAR PATH TO PERFORMANCE.",
        "subline": "Course + app workflow built for modern DDJ practice.",
        "support": "12 lessons | DDJ-FLX4 | DDJ-400 | rekordbox / Serato / Mixxx",
        "layout": "workflow",
        "accent_pill": "COURSE + WORKFLOW",
        "x_focus": 0.56,
        "zoom": 1.03,
    },
    {
        "name": "frame_05",
        "shot": "Offer",
        "source": ("video", "controller", 5.71),
        "title": "START WITH AI. BUILD TOWARD FULL DJ CERTIFICATION.",
        "subline": "Three launch tracks. One premium training system.",
        "support": None,
        "layout": "offer",
        "accent_pill": "FOUNDING COHORT",
        "x_focus": 0.62,
        "zoom": 1.03,
    },
    {
        "name": "frame_06",
        "shot": "CTA",
        "source": ("video", "crowd", 2.29),
        "title": "JOIN THE FOUNDING COHORT. BUILD REAL DJ CONFIDENCE.",
        "subline": "88 seats only for the first GR8T Sphere DJ launch.",
        "support": None,
        "layout": "cta",
        "accent_pill": "ENROL NOW",
        "x_focus": 0.50,
        "zoom": 1.02,
    },
]

FINAL_SCENES = [
    {
        "start": 0,
        "duration": 8,
        "source": ("video", "practice"),
        "source_window": (0.0, 1.15),
        "title": "LEARN TO DJ. GET COACHED WHILE YOU PLAY.",
        "subline": "GR8T Practice Companion + DJ Certificate",
        "layout": "left_hero",
        "accent_pill": "COURSE + APP BUNDLE",
        "x_focus": 0.54,
        "zoom": 1.02,
    },
    {
        "start": 8,
        "duration": 8,
        "source": ("video", "ui"),
        "source_window": (0.0, 1.6),
        "title": "PRACTISING ALONE MAKES BAD HABITS FEEL NORMAL.",
        "subline": "Delayed feedback slows progress and kills confidence.",
        "layout": "problem",
        "accent_pill": "THE PROBLEM",
        "x_focus": 0.52,
        "zoom": 1.02,
    },
    {
        "start": 16,
        "duration": 8,
        "source": ("video", "ui"),
        "source_window": (3.43, 4.9),
        "title": "THE APP COACHES YOU WHILE YOU MIX.",
        "subline": "Live prompts and proof moments keep every practice block on track.",
        "layout": "app_proof",
        "accent_pill": "THE SOLUTION",
        "proof_text": "72% of beginners quit in year one without structure.",
        "x_focus": 0.54,
        "zoom": 1.04,
    },
    {
        "start": 24,
        "duration": 8,
        "source": ("video", "controller"),
        "source_window": (3.43, 5.3),
        "title": "12 LESSONS. CLEAR MILESTONES. FASTER DJ GROWTH.",
        "subline": "From setup and beatmatching to transitions and set flow.",
        "layout": "workflow",
        "accent_pill": "THE PATHWAY",
        "support": "12 lessons | setup | beatmatching | transitions | set flow",
        "x_focus": 0.56,
        "zoom": 1.03,
    },
    {
        "start": 32,
        "duration": 8,
        "source": ("video", "controller"),
        "source_window": (4.57, 6.86),
        "title": "WORKS BEST WITH DDJ-FLX4 AND DDJ-400.",
        "subline": "Built around rekordbox, Serato, and Mixxx practice workflows.",
        "layout": "hardware",
        "accent_pill": "CONTROLLER FIT",
        "x_focus": 0.62,
        "zoom": 1.03,
    },
    {
        "start": 40,
        "duration": 8,
        "source": ("video", "crowd"),
        "source_window": (0.0, 3.43),
        "title": "TRAIN WITH MORE CLARITY. PLAY WITH MORE CONFIDENCE.",
        "subline": "Better practice quality. Better retention. Better readiness.",
        "layout": "outcome",
        "accent_pill": "THE OUTCOME",
        "x_focus": 0.50,
        "zoom": 1.02,
    },
    {
        "start": 48,
        "duration": 6,
        "source": ("video", "controller"),
        "source_window": (5.71, 6.86),
        "title": "AI STARTER. HYBRID STARTER. FULL DJ CERTIFICATE.",
        "subline": "Founding cohort pricing. 88 seats only.",
        "layout": "offer",
        "accent_pill": "THE OFFER",
        "x_focus": 0.62,
        "zoom": 1.03,
    },
    {
        "start": 54,
        "duration": 6,
        "source": ("video", "crowd"),
        "source_window": (1.14, 3.43),
        "title": "JOIN THE NEXT GENERATION OF DJ TRAINING.",
        "subline": "GR8T Practice Companion + GR8T Sphere DJ Certificate",
        "layout": "cta",
        "accent_pill": "ENROL NOW",
        "x_focus": 0.50,
        "zoom": 1.02,
    },
]


READERS: dict[str, imageio.Reader] = {}
VIDEO_META: dict[str, tuple[float, float]] = {}
IMAGE_CACHE: dict[str, Image.Image] = {}
NOISE_CACHE: dict[int, Image.Image] = {}


def load_font(size: int, bold: bool = False) -> ImageFont.ImageFont:
    candidates = []
    if bold:
        candidates += [
            Path(r"C:\Windows\Fonts\impact.ttf"),
            Path(r"C:\Windows\Fonts\arialbd.ttf"),
            Path(r"C:\Windows\Fonts\bahnschrift.ttf"),
        ]
    candidates += [
        Path(r"C:\Windows\Fonts\arial.ttf"),
        Path(r"C:\Windows\Fonts\segoeui.ttf"),
    ]
    for path in candidates:
        if path.exists():
            return ImageFont.truetype(str(path), size=size)
    return ImageFont.load_default()


FONT_HEADLINE = load_font(112, bold=True)
FONT_SUBLINE = load_font(40, bold=True)
FONT_SUPPORT = load_font(26, bold=False)
FONT_PILL = load_font(24, bold=True)
FONT_CARD_LABEL = load_font(20, bold=True)
FONT_CONTACT = load_font(34, bold=True)


def clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


def ease_out_cubic(t: float) -> float:
    t = clamp(t)
    return 1 - (1 - t) ** 3


def ease_in_out(t: float) -> float:
    t = clamp(t)
    return 3 * t * t - 2 * t * t * t


def ensure_dirs() -> None:
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def get_reader(video_key: str) -> imageio.Reader:
    path = str(SOURCE_VIDEOS[video_key])
    if path not in READERS:
        READERS[path] = imageio.get_reader(path)
    return READERS[path]


def get_video_meta(video_key: str) -> tuple[float, float]:
    path = str(SOURCE_VIDEOS[video_key])
    if path not in VIDEO_META:
        reader = get_reader(video_key)
        meta = reader.get_meta_data()
        fps = float(meta.get("fps", 24.0))
        duration = float(meta.get("duration", 0.0))
        VIDEO_META[path] = (fps, duration)
    return VIDEO_META[path]


def load_source_image(image_key: str) -> Image.Image:
    path = str(IMAGE_SOURCES[image_key])
    if path not in IMAGE_CACHE:
        IMAGE_CACHE[path] = Image.open(path).convert("RGBA")
    return IMAGE_CACHE[path].copy()


def fit_cover(
    img: Image.Image,
    width: int,
    height: int,
    zoom: float = 1.0,
    x_focus: float = 0.5,
    y_focus: float = 0.5,
) -> Image.Image:
    src_w, src_h = img.size
    scale = max(width / src_w, height / src_h) * zoom
    resized = img.resize((int(src_w * scale), int(src_h * scale)), Image.Resampling.LANCZOS)
    crop_x = int((resized.width - width) * x_focus)
    crop_y = int((resized.height - height) * y_focus)
    crop_x = max(0, min(crop_x, max(0, resized.width - width)))
    crop_y = max(0, min(crop_y, max(0, resized.height - height)))
    return resized.crop((crop_x, crop_y, crop_x + width, crop_y + height))


def sample_video_frame(
    video_key: str,
    second: float,
    zoom: float = 1.0,
    x_focus: float = 0.5,
    y_focus: float = 0.5,
) -> Image.Image:
    reader = get_reader(video_key)
    fps, duration = get_video_meta(video_key)
    clamped = max(0.0, min(second, max(0.0, duration - (1 / fps))))
    index = int(clamped * fps)
    frame = Image.fromarray(reader.get_data(index)).convert("RGBA")
    return fit_cover(frame, WIDTH, HEIGHT, zoom=zoom, x_focus=x_focus, y_focus=y_focus)


def build_base_plate(scene: dict, progress: float = 0.0) -> Image.Image:
    source = scene["source"]
    source_type = source[0]
    zoom = scene.get("zoom", 1.03) + progress * scene.get("zoom_step", 0.03)
    x_focus = scene.get("x_focus", 0.5)
    y_focus = scene.get("y_focus", 0.5)
    if source_type == "video":
        _, video_key, second = source
        return sample_video_frame(video_key, second, zoom=zoom, x_focus=x_focus, y_focus=y_focus)
    _, image_key = source
    return fit_cover(load_source_image(image_key), WIDTH, HEIGHT, zoom=zoom, x_focus=x_focus, y_focus=y_focus)


def build_timeline_plate(scene: dict, local_t: float) -> Image.Image:
    source = scene["source"]
    source_type = source[0]
    source_key = source[1]
    base_zoom = scene.get("zoom", 1.03)
    zoom_step = scene.get("zoom_step", 0.03)
    x_focus = scene.get("x_focus", 0.5)
    y_focus = scene.get("y_focus", 0.5)
    x_drift = scene.get("x_drift", 0.012)
    if source_type == "image":
        img = load_source_image(source_key)
        return fit_cover(img, WIDTH, HEIGHT, zoom=base_zoom + local_t * zoom_step, x_focus=x_focus, y_focus=y_focus)

    start, end = scene["source_window"]
    second = start + (end - start) * clamp(local_t)
    drifted_x = x_focus + math.sin(local_t * math.pi) * x_drift
    return sample_video_frame(
        source_key,
        second,
        zoom=base_zoom + local_t * zoom_step,
        x_focus=drifted_x,
        y_focus=y_focus,
    )


def grade(img: Image.Image) -> Image.Image:
    base = img.convert("RGB")
    base = ImageEnhance.Contrast(base).enhance(1.06)
    base = ImageEnhance.Color(base).enhance(0.88)
    blue_wash = Image.new("RGB", base.size, (14, 46, 112))
    amber_wash = Image.new("RGB", base.size, (58, 28, 4))
    mixed = Image.blend(base, blue_wash, 0.26)
    mixed = Image.blend(mixed, amber_wash, 0.09)

    vignette = Image.new("L", base.size, 0)
    d = ImageDraw.Draw(vignette)
    d.ellipse((-220, -110, WIDTH + 220, HEIGHT + 160), fill=220)
    vignette = vignette.filter(ImageFilter.GaussianBlur(radius=110))
    dark = Image.new("RGB", base.size, BG)
    mixed = Image.composite(mixed, dark, vignette)
    return mixed.convert("RGBA")


def add_noise(img: Image.Image, opacity: int = 10) -> Image.Image:
    if opacity not in NOISE_CACHE:
        rng = np.random.default_rng(7 + opacity)
        arr = rng.integers(0, 24, (HEIGHT, WIDTH), dtype=np.uint8)
        noise = Image.fromarray(arr, mode="L").convert("RGBA")
        noise.putalpha(opacity)
        NOISE_CACHE[opacity] = noise
    return Image.alpha_composite(img.convert("RGBA"), NOISE_CACHE[opacity])


def draw_logo(base: Image.Image) -> None:
    logo = load_source_image("logo")
    logo.thumbnail((240, 80))
    base.alpha_composite(logo, (72, 42))


def wrap_by_width(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, max_width: int) -> list[str]:
    words = text.split()
    if not words:
        return []
    lines = [words[0]]
    for word in words[1:]:
        attempt = f"{lines[-1]} {word}"
        box = draw.textbbox((0, 0), attempt, font=font, stroke_width=2)
        if (box[2] - box[0]) <= max_width:
            lines[-1] = attempt
        else:
            lines.append(word)
    return lines


def draw_pill(draw: ImageDraw.ImageDraw, x: int, y: int, text: str, fill: tuple[int, int, int, int] = PANEL) -> None:
    box = draw.textbbox((0, 0), text, font=FONT_PILL)
    width = (box[2] - box[0]) + 46
    draw.rounded_rectangle((x, y, x + width, y + 48), radius=24, fill=fill, outline=(255, 255, 255, 18), width=2)
    draw.text((x + 22, y + 10), text, font=FONT_PILL, fill=AMBER)


def draw_text_block(draw: ImageDraw.ImageDraw, scene: dict, opacity: float = 1.0) -> None:
    x = 154
    y = 148
    text_alpha = int(255 * opacity)
    muted_alpha = int(230 * opacity)
    draw_pill(draw, x, y, scene["accent_pill"], fill=(PANEL[0], PANEL[1], PANEL[2], int(210 * opacity)))
    y += 92
    headline_lines = wrap_by_width(draw, scene["title"], FONT_HEADLINE, scene.get("text_width", 700))
    for line in headline_lines:
        draw.text(
            (x, y),
            line,
            font=FONT_HEADLINE,
            fill=TEXT + (text_alpha,),
            stroke_width=3,
            stroke_fill=(0, 0, 0, int(180 * opacity)),
        )
        y += 104
    y += 8
    draw.text((x, y), scene["subline"], font=FONT_SUBLINE, fill=ORANGE + (text_alpha,))
    y += 76
    if scene.get("support"):
        support_lines = textwrap.wrap(scene["support"], width=56, break_long_words=False)
        for line in support_lines[:2]:
            draw.text((x, y), line, font=FONT_SUPPORT, fill=MUTED + (muted_alpha,))
            y += 42


def draw_offer_panel(draw: ImageDraw.ImageDraw) -> None:
    x0, y0, x1, y1 = 1190, 332, 1768, 710
    draw.rounded_rectangle((x0, y0, x1, y1), radius=28, fill=PANEL, outline=(255, 255, 255, 18), width=2)
    draw.text((x0 + 32, y0 + 24), "3 LAUNCH TRACKS", font=FONT_CARD_LABEL, fill=SOFT_MUTED)

    rows = [
        ("AI STARTER", "USD 49"),
        ("HYBRID STARTER", "USD 99"),
        ("FULL DJ CERTIFICATE", "USD 249"),
    ]
    label_font = load_font(30, bold=True)
    price_font = load_font(42, bold=True)
    row_y = y0 + 86
    for idx, (label, price) in enumerate(rows):
        if idx > 0:
            draw.line((x0 + 28, row_y - 20, x1 - 28, row_y - 20), fill=(255, 255, 255, 18), width=2)
        draw.text((x0 + 32, row_y), label, font=label_font, fill=TEXT)
        price_box = draw.textbbox((0, 0), price, font=price_font)
        price_width = price_box[2] - price_box[0]
        draw.text((x1 - price_width - 32, row_y - 6), price, font=price_font, fill=TEXT)
        row_y += 92


def draw_workflow_strip(draw: ImageDraw.ImageDraw, strip: str) -> None:
    box = draw.textbbox((0, 0), strip, font=FONT_PILL)
    width = box[2] - box[0] + 64
    x = WIDTH - width - 116
    y = 872
    draw.rounded_rectangle((x, y, x + width, y + 56), radius=28, fill=PANEL_SOFT, outline=(255, 255, 255, 15), width=2)
    draw.text((x + 30, y + 13), strip, font=FONT_PILL, fill=TEXT)


def draw_problem_line(draw: ImageDraw.ImageDraw) -> None:
    x = 158
    y = 900
    draw.rounded_rectangle((x, y, x + 864, y + 62), radius=30, fill=PANEL_SOFT, outline=(255, 255, 255, 14), width=2)
    draw.text((x + 28, y + 15), "Practice alone -> repeat errors -> slower progress", font=FONT_PILL, fill=TEXT)


def draw_proof_band(draw: ImageDraw.ImageDraw, text: str) -> None:
    x = 1154
    y = 874
    w = 626
    h = 64
    draw.rounded_rectangle((x, y, x + w, y + h), radius=30, fill=PANEL, outline=(255, 255, 255, 16), width=2)
    draw.text((x + 26, y + 16), text, font=FONT_PILL, fill=TEXT)


def draw_cta_band(draw: ImageDraw.ImageDraw, text: str) -> None:
    x, y, w, h = 150, 898, 1140, 62
    draw.rounded_rectangle((x, y, x + w, y + h), radius=30, fill=PANEL, outline=(255, 255, 255, 16), width=2)
    draw.text((x + 28, y + 14), text, font=FONT_PILL, fill=TEXT)


def compose_scene(scene: dict, base_plate: Image.Image, preview: bool, local_t: float = 0.0) -> Image.Image:
    frame = add_noise(grade(base_plate), 8)
    overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay, "RGBA")

    draw.rectangle((0, 0, 1030, HEIGHT), fill=(6, 8, 12, 96))
    draw.rectangle((0, 0, WIDTH, 168), fill=(5, 7, 11, 34))
    draw.polygon([(0, 0), (1180, 0), (880, HEIGHT), (0, HEIGHT)], fill=(4, 6, 10, 110))
    draw_logo(overlay)

    opacity = 1.0 if preview else ease_out_cubic(min(1.0, local_t / 0.22))
    draw_text_block(draw, scene, opacity=opacity)

    layout = scene["layout"]
    if layout == "problem":
        draw_problem_line(draw)
    elif layout == "app_proof":
        draw_proof_band(draw, scene["proof_text"])
    elif layout == "workflow":
        draw_workflow_strip(
            draw,
            scene.get("support", "12 lessons | DDJ-FLX4 | DDJ-400 | rekordbox / Serato / Mixxx"),
        )
    elif layout == "offer":
        draw_offer_panel(draw)
        draw_cta_band(draw, "FOUNDING COHORT | 88 SEATS ONLY | COURSE + APP")
    elif layout == "cta":
        draw_cta_band(draw, "ENROL NOW | GR8T PRACTICE COMPANION + DJ CERTIFICATE")
    elif layout == "hardware":
        draw_cta_band(draw, "BEST WITH DDJ-FLX4 / DDJ-400 | FITS REKORDBOX / SERATO / MIXXX")
    elif layout == "outcome":
        draw_cta_band(draw, "BETTER PRACTICE QUALITY | STRONGER RETENTION | MORE CONFIDENCE")

    return Image.alpha_composite(frame, overlay)


def make_preview_frame(scene: dict) -> Image.Image:
    base = build_base_plate(scene)
    return compose_scene(scene, base, preview=True)


def build_contact_sheet(paths: list[Path]) -> Image.Image:
    thumb_w = 600
    thumb_h = 338
    gap = 20
    columns = 3
    rows = 2
    sheet_w = columns * thumb_w + (columns + 1) * gap
    sheet_h = rows * thumb_h + (rows + 1) * gap
    sheet = Image.new("RGB", (sheet_w, sheet_h), BG)
    draw = ImageDraw.Draw(sheet)

    for idx, path in enumerate(paths):
        row = idx // columns
        col = idx % columns
        x = gap + col * (thumb_w + gap)
        y = gap + row * (thumb_h + gap)
        thumb = Image.open(path).convert("RGB").resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        sheet.paste(thumb, (x, y))
        label = f"{idx + 1}. {PREVIEW_SCENES[idx]['shot']}"
        draw.text((x + 16, y + 16), label, font=FONT_CONTACT, fill=TEXT, stroke_width=2, stroke_fill=(0, 0, 0))
    return sheet


def render_preview() -> list[Path]:
    ensure_dirs()
    outputs: list[Path] = []
    for scene in PREVIEW_SCENES:
        frame = make_preview_frame(scene)
        out = PREVIEW_DIR / f"{scene['name']}.png"
        frame.save(out)
        outputs.append(out)
    contact_sheet = build_contact_sheet(outputs)
    contact_sheet.save(PREVIEW_DIR / "contact_sheet.png")
    return outputs


def scene_at(second: float) -> tuple[dict, float]:
    for scene in FINAL_SCENES:
        if scene["start"] <= second < scene["start"] + scene["duration"]:
            return scene, (second - scene["start"]) / scene["duration"]
    last = FINAL_SCENES[-1]
    return last, 1.0


def render_timeline_frame(second: float) -> np.ndarray:
    scene, local_t = scene_at(second)
    base = build_timeline_plate(scene, local_t)
    current = compose_scene(scene, base, preview=False, local_t=local_t)

    fade = 0.45
    remaining = (scene["start"] + scene["duration"]) - second
    if remaining < fade:
        next_index = FINAL_SCENES.index(scene) + 1
        if next_index < len(FINAL_SCENES):
            next_scene = FINAL_SCENES[next_index]
            next_base = build_timeline_plate(next_scene, 0.0)
            upcoming = compose_scene(next_scene, next_base, preview=False, local_t=0.0)
            blend = ease_in_out(1 - (remaining / fade))
            current = Image.blend(current, upcoming, blend)

    return np.array(current.convert("RGB"))


def envelope(length: int, attack: int, decay: int) -> np.ndarray:
    env = np.ones(length, dtype=np.float32)
    if attack > 0:
        env[:attack] = np.linspace(0.0, 1.0, attack, endpoint=False)
    if decay > 0:
        env[-decay:] = np.linspace(1.0, 0.0, decay, endpoint=False)
    return env


def synth_music(seconds: int) -> np.ndarray:
    total = seconds * SAMPLE_RATE
    t = np.arange(total, dtype=np.float32) / SAMPLE_RATE
    audio = np.zeros(total, dtype=np.float32)
    bpm = 118
    beat = 60.0 / bpm
    beat_samples = int(beat * SAMPLE_RATE)

    kick_len = int(0.19 * SAMPLE_RATE)
    kick_env = envelope(kick_len, int(0.002 * SAMPLE_RATE), kick_len - int(0.002 * SAMPLE_RATE))
    kick_t = np.arange(kick_len) / SAMPLE_RATE
    kick = np.sin(2 * np.pi * (96 * np.exp(-kick_t * 11)) * kick_t) * kick_env * 0.95

    hat_len = int(0.05 * SAMPLE_RATE)
    hat_env = envelope(hat_len, 8, hat_len - 8)
    hat = (np.random.rand(hat_len).astype(np.float32) * 2 - 1) * hat_env * 0.12

    snare_len = int(0.17 * SAMPLE_RATE)
    snare_env = envelope(snare_len, int(0.002 * SAMPLE_RATE), snare_len - int(0.002 * SAMPLE_RATE))
    snare = (np.random.rand(snare_len).astype(np.float32) * 2 - 1) * snare_env * 0.18

    bass = 0.07 * np.sin(2 * np.pi * 49 * t) + 0.03 * np.sin(2 * np.pi * 98 * t)
    bass *= 0.65 + 0.35 * np.sin(2 * np.pi * (1 / beat) * t + 0.45)
    audio += bass

    for n in range(int(seconds / beat) + 4):
        start = int(n * beat_samples)
        if start + kick_len < total:
            audio[start:start + kick_len] += kick
        hat_start = start + beat_samples // 2
        if hat_start + hat_len < total:
            audio[hat_start:hat_start + hat_len] += hat
        if n % 4 in (1, 3) and start + snare_len < total:
            audio[start:start + snare_len] += snare

    pad = 0.03 * np.sin(2 * np.pi * 220 * t) + 0.025 * np.sin(2 * np.pi * 330 * t)
    pad *= 0.5 + 0.5 * np.sin(2 * np.pi * 0.06 * t)
    audio += pad

    peak = np.max(np.abs(audio)) or 1.0
    audio = audio / peak * 0.88
    stereo = np.stack([audio, audio], axis=1)
    return stereo


def write_wav(path: Path, audio: np.ndarray) -> None:
    pcm = np.int16(np.clip(audio, -1.0, 1.0) * 32767)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm.tobytes())


def mux_audio(video_path: Path, audio_path: Path, out_path: Path) -> None:
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run(
        [
            ffmpeg,
            "-y",
            "-i",
            str(video_path),
            "-i",
            str(audio_path),
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            str(out_path),
        ],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )


def render_final() -> Path:
    ensure_dirs()
    silent_path = OUTPUT_DIR / "gr8t_dj_bundle_60s_master_silent.mp4"
    audio_path = OUTPUT_DIR / "gr8t_dj_bundle_60s_master.wav"
    final_path = OUTPUT_DIR / "gr8t_dj_bundle_60s_master.mp4"

    writer = imageio.get_writer(str(silent_path), fps=FPS, codec="libx264", quality=8, macro_block_size=None)
    try:
        for frame_idx in range(MASTER_SECONDS * FPS):
            second = frame_idx / FPS
            writer.append_data(render_timeline_frame(second))
    finally:
        writer.close()

    music = synth_music(MASTER_SECONDS)
    write_wav(audio_path, music)
    mux_audio(silent_path, audio_path, final_path)
    return final_path


def close_readers() -> None:
    for reader in READERS.values():
        try:
            reader.close()
        except Exception:
            pass


def main() -> None:
    parser = argparse.ArgumentParser(description="Render the redesigned GR8T DJ promo workflow.")
    parser.add_argument("mode", choices=["preview", "final"], help="Render preview frames or the final master.")
    args = parser.parse_args()

    try:
        if args.mode == "preview":
            paths = render_preview()
            for path in paths:
                print(path)
            print(PREVIEW_DIR / "contact_sheet.png")
        else:
            print(render_final())
    finally:
        close_readers()


if __name__ == "__main__":
    main()
