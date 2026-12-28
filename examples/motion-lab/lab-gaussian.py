"""Build synchronized pump comparisons with NumPy, OpenCV, Pillow and FFmpeg.
Pass a Korean TrueType font as the argument. Run next to the P21 files.
"""

import subprocess
import sys
from pathlib import Path

import cv2 as cv
import numpy as np
import reconstruct as rec
from PIL import Image, ImageDraw, ImageFont


def encode(frames, dest):
    h, w = frames[0].shape[:2]
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "bgr24",
            "-s",
            f"{w}x{h}",
            "-r",
            "15",
            "-i",
            "-",
            "-c:v",
            "libx264",
            "-crf",
            "14",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            dest,
        ],
        input=frames.tobytes(),
        check=True,
    )


def read(name):
    cap = cv.VideoCapture(name)
    frames = np.stack([cap.read()[1] for _ in range(120)])
    cap.release()
    return frames


def make(hz, x, y):
    # Reuse the P21 detector and renderer. The original frame supplies all colours.
    u = rec.band(flow, hz)
    frames = np.stack([rec.warp(f, 19 * u[i % 12]) for i, f in enumerate(source)])
    filtered = f"lab-soft{hz}.mp4"
    encode(frames, filtered)
    panel = np.zeros((120, 540, 432, 3), np.uint8)
    for j, (title, name) in enumerate(
        zip(
            ["정답", "적용 전", "적용 후"],
            [f"plant-{hz}.mp4", f"lab-estimate{hz}.mp4", filtered],
            strict=True,
        )
    ):
        v = read(name)[:, y : y + 72, x : x + 216]
        label = Image.new("RGB", (432, 36), "#153638")
        draw = ImageDraw.Draw(label)
        draw.text((12, 18), title, anchor="lm", fill="white", font=font)
        draw.text(
            (418, 18),
            f"{hz} Hz   ·   목표 20배",
            anchor="rm",
            fill="#ffda93",
            font=font,
        )
        start = j * 180
        panel[:, start : start + 36] = np.asarray(label)[:, :, ::-1]
        for i, f in enumerate(v):
            panel[i, start + 36 : start + 180] = cv.resize(
                f, (432, 144), interpolation=cv.INTER_CUBIC
            )
        if hz == 10:
            panel[:, start + 36 : start + 180 : 6, 210:213] = (89, 210, 255)
        else:
            panel[:, start + 36 + 72 : start + 36 + 74, ::6] = (89, 210, 255)
    encode(panel, f"lab-three{hz}.mp4")
    sheet = np.vstack([np.hstack(panel[i : i + 4]) for i in range(0, 12, 4)])
    assert cv.imwrite(f"lab-three{hz}.jpg", sheet, [cv.IMWRITE_JPEG_QUALITY, 95])


if __name__ == "__main__":
    font = ImageFont.truetype(str(Path(sys.argv[1])), 21)
    source = rec.read("input", 120)
    rec.sheet = lambda *args: None
    flow = rec.detect(np.stack([cv.GaussianBlur(f, (9, 9), 1.5) for f in source]))
    make(10, 108, 191)
    make(20, 462, 34)
