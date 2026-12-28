"""Compare three local reconstructions at 10 Hz, without using the known displacement."""

from reconstruct import band, cv, gray, np, read, sheet, warp

v = read("input", 120)[:, 130:264, 62:342].astype("float32")
g = gray(v.astype("uint8"))
x = cv.Sobel(g[0], -1, 1, 0, scale=1 / 8)
y = cv.Sobel(g[0], -1, 0, 1, scale=1 / 8)
G = np.stack([x, y], -1).reshape(-1, 2)
u = (g[0] - g).reshape(120, -1) @ np.linalg.pinv(G).T
move = band(u, 10)
coords = [warp(f, 4 * d) for f, d in zip(v, move)]
brightness = v[:12] + 4 * band(g, 10)[..., None]
# Measure phase relative to the first frame, dropping weak coefficients.
z = np.fft.fft2(g, axes=(1, 2))
theta = np.angle(z * z[0].conj())
rot = 4 * band(theta, 10) * (abs(z[0]) > 10000)
rot[:, 0, 0] = 0
rot[:, 67, :] = 0
rot[:, :, 140] = 0
changed = np.fft.ifft2(z[:12] * np.exp(1j * rot), axes=(1, 2)).real
phase = v[:12] + (changed - g[:12])[..., None]
for key, frames in zip(
    ["source", "coord", "brightness", "angle"], [v[:12], coords, brightness, phase]
):
    sheet(key, [f[11:123, 40:240] for f in frames])
