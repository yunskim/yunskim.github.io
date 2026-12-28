"""Run beside reconstruct.py and plant-input.mp4. No reference video is used."""

import json
from pathlib import Path
import numpy as np
import cv2 as cv
import reconstruct as r

video = r.read("input", 120)
gray = r.gray(video)
# Suppress preview writes from the original detector.
r.sheet = lambda *args: None
flow = r.detect(video)
gx, gy = cv.spatialGradient(gray[0].astype("uint8"))
x, y = 208, 228
data = dict(
    gx=gx[y, x] / 8,
    gy=gy[y, x] / 8,
    patch=gray[:12, y - 2 : y + 3, x - 2 : x + 3].astype(int).tolist(),
    raw=flow[:12, y, x].round(6).tolist(),
)
print("3번 기울기와 변위", data["gx"], data["gy"], data["raw"][3])
# A and B use one fixed pixel per component, never the regional median.
points = np.stack([flow[:, y, x, 0], flow[:, 36, 550, 1]], axis=1)
data["records"] = points.T.round(6).tolist()
data["spectrum"] = (abs(np.fft.rfft(points, axis=0))[1:31].T / 60).tolist()
for h in (10, 20):
    u = r.band(flow, h)
    a = r.band(gray, h)
    print(h, "Hz · A 3번 / B 2번", u[3, y, x], u[2, 36, 550])
    # Same 20 by 11 grid on all three panels, spacing 40 pixels.
    sl = np.s_[:, 20:441:40, 20:800:40]
    data[str(h)] = dict(
        signal=r.band(points, h).T.tolist(),
        light=np.sqrt(2 * np.mean(a[sl] ** 2, axis=0)).round(2).tolist(),
        grid=u[sl].round(5).tolist(),
    )
    if h == 10:
        data["render"] = []
        for i, f in enumerate(video[:12]):
            q = np.array([222, 228], dtype="float32")
            d = u[i, 228, 222] * 19
            pos = q - d
            # OpenCV quantizes the interpolation phase to 1/32 of a pixel.
            base = np.floor(np.round(pos * 32) / 32).astype(int) - 1
            l, t = base
            window = f[t : t + 4, l : l + 4]
            out = r.warp(f, 19 * u[i])
            color = out[228, 222]
            sample = cv.remap(
                window,
                (pos - base).astype("float32").reshape(1, 1, 2),
                None,
                cv.INTER_CUBIC,
            )
            np.testing.assert_array_equal(color, sample[0, 0])
            data["render"].append(
                dict(
                    delta=d.tolist(),
                    rows=[im[228, 200:245, ::-1].tolist() for im in (f, out)],
                    pos=pos.tolist(),
                    base=base.tolist(),
                    window=window[:, :, ::-1].tolist(),
                    rgb=color[::-1].tolist(),
                )
            )
            if i == 3:
                print("3번 원본 좌표", pos, "출력 RGB", color[::-1])


def compact(v):
    if isinstance(v, dict):
        return {k: compact(a) for k, a in v.items()}
    if isinstance(v, list):
        return [compact(a) for a in v]
    return round(float(v), 6) if isinstance(v, (float, np.floating)) else v


Path("pump-trace.js").write_text(
    "window.pumpTrace=" + json.dumps(compact(data), separators=(",", ":")) + ";\n"
)
