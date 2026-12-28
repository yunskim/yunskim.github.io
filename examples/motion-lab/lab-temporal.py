"""Two-scale analysis. Addition and subtraction are done before display clipping."""

from reconstruct import band, cv, np, read, sheet

video = read("input", 120)
src = video[:12].astype("float32")


def smooth(f):
    return cv.pyrUp(cv.pyrDown(f))


low = np.stack([smooth(f) for f in src])
sheet("low", low)
sheet("high", 128 + 8 * (src - low))
for hz in [10, 20]:
    change = band(video.astype("float32"), hz)
    coarse = np.stack([smooth(f) for f in change])
    fine = change - coarse
    assert np.allclose(coarse + fine, change, atol=1e-5)
    for key, v in [("coarse", coarse), ("fine", fine), ("all", change)]:
        sheet(key + str(hz), src + 4 * v)
