"""Move conjugate Fourier pairs together, preserving all unselected frequencies."""

from reconstruct import np, read, sheet

frame = read("input", 1)[0].astype("float32")
y, x = np.meshgrid(np.fft.fftfreq(450), np.fft.fftfreq(800), indexing="ij")
z = np.fft.fft2(frame, axes=(0, 1))
for j in range(4):
    axis = x if j % 2 == 0 else y
    mask = (abs(x) >= abs(y)) if j % 2 == 0 else (abs(y) > abs(x))
    mask &= (np.hypot(x, y) < 1 / 24) if j < 2 else (np.hypot(x, y) >= 1 / 24)
    mask[0, 0] = False
    part = z * mask[..., None]

    def component(t, part=part, axis=axis):
        return np.fft.ifft2(
            part * np.exp(-2j * np.pi * t * axis[..., None]), axes=(0, 1)
        ).real

    layers = [component(t) for t in range(12)]
    restored = [frame - layers[0] + v for v in layers]
    assert np.max(abs(restored[0] - frame)) < 1e-4
    sheet("part" + str(j), [128 + 2 * v for v in layers])
    sheet("mix" + str(j), restored)
