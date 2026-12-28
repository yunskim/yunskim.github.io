"""Run beside plant-input.mp4 with NumPy, opencv-python and FFmpeg. Ground truth is read last."""

import json
import subprocess
from pathlib import Path

import cv2 as cv
import numpy as np


def read(name, n):
    cap = cv.VideoCapture("plant-" + name + ".mp4")
    frames = np.stack([cap.read()[1] for _ in range(n)])
    cap.release()
    return frames


def sheet(name, frames):
    small = [
        cv.resize(
            np.clip(f, 0, 255).astype("uint8"), (400, 225), interpolation=cv.INTER_AREA
        )
        for f in frames
    ]
    assert len(small) == 12
    assert cv.imwrite(
        "lab-" + name + ".jpg",
        np.vstack([np.hstack(small[i : i + 4]) for i in range(0, 12, 4)]),
        [cv.IMWRITE_JPEG_QUALITY, 94],
    )


def band(data, hz):
    t = np.arange(len(data)) * 2 * np.pi * hz / 120
    basis = np.stack([np.cos(t), np.sin(t)], axis=1).astype("float32")
    return ((basis[:12] * (2 / len(t))) @ (basis.T @ data.reshape(len(t), -1))).reshape(
        12, *data.shape[1:]
    )


def gray(video):
    return np.stack([cv.cvtColor(f, cv.COLOR_BGR2GRAY) for f in video]).astype(
        "float32"
    )


def warp(frame, flow):
    y, x = np.indices(frame.shape[:2], dtype="float32")
    return cv.remap(
        frame,
        x - flow[..., 0],
        y - flow[..., 1],
        cv.INTER_CUBIC,
        borderMode=cv.BORDER_REPLICATE,
    )


def detect(video):
    g = gray(video)
    ref = g[0]
    gx, gy = cv.spatialGradient(ref.astype("uint8"))
    x, y = gx.astype("float32") / 8, gy.astype("float32") / 8

    def avg(f):
        return cv.boxFilter(f, -1, (27, 27))

    a, b, c = avg(x * x) + 2, avg(x * y), avg(y * y) + 2

    def solve(d):
        u, v = avg(x * d), avg(y * d)
        return np.stack(
            [(c * u - b * v) / (a * c - b * b), (a * v - b * u) / (a * c - b * b)],
            axis=-1,
        )

    d = ref - g
    sheet("diff", 128 - 6 * d[:12])
    sheet("gx", [128 + 2 * x] * 12)
    sheet("gy", [128 + 2 * y] * 12)
    return np.stack([solve(z) for z in d])


def probes(u):
    return [
        [
            round(float(np.median(f[155:260, 100:320, 0])), 3),
            round(float(np.median(f[32:93, 520:581, 1])), 3),
        ]
        for f in u
    ]


if __name__ == "__main__":
    video = read("input", 120)
    sheet("input", video[:12])
    flow = detect(video)
    info = {"raw": probes(flow[:12])}
    for hz in [10, 20]:
        u = band(flow, hz)
        # At 120 Hz both selected sinusoids repeat after 12 samples.
        # Reuse only the displacement, always read the current source frame.
        out = np.stack([warp(f, 19 * u[i % 12]) for i, f in enumerate(video)])
        subprocess.run(
            [
                "ffmpeg",
                "-loglevel",
                "error",
                "-y",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "bgr24",
                "-s",
                "800x450",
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
                f"lab-estimate{hz}.mp4",
            ],
            input=out.tobytes(),
            check=True,
        )
        sheet("out" + str(hz), out[:12])
        info[str(hz)] = probes(u)
        for name, v in [("raw", flow[:12]), (str(hz), u)]:
            info["grid" + name] = (
                np.rint(v[:, 20::40, 20::40] * 100).astype(int).reshape(12, -1).tolist()
            )
    for hz in [10, 20]:
        ref = read(str(hz), 12)
        sheet("target" + str(hz), ref)
        print(hz, info[str(hz)])
    Path("lab-data.js").write_text(
        "window.motionField=" + json.dumps(info, separators=(",", ":")) + ";\n"
    )
