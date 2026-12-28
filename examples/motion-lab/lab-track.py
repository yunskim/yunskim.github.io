import cv2 as cv
import numpy as np

for h, x, y, w, r, k in [(10, 90, 148, 225, 110, 0), (20, 520, 30, 53, 100, 1)]:
    for path in ["plant-input", "lab-estimate" + str(h), "plant-" + str(h)]:
        cap = cv.VideoCapture(path + ".mp4")
        frames = np.stack(
            [cv.cvtColor(cap.read()[1], cv.COLOR_BGR2GRAY) for i in range(120)]
        )
        cap.release()
        sample = frames[0, y : y + r, x : x + w]

        def match(f, x=x, y=y, w=w, r=r, sample=sample, k=k):
            score = cv.matchTemplate(
                f[y - 16 : y + r + 16, x - 16 : x + w + 16], sample, cv.TM_CCOEFF_NORMED
            )
            i, j = np.unravel_index(np.argmax(score), score.shape)
            z = score[i, :] if k == 0 else score[:, j]
            p = [j, i][k]
            if p in [0, 32]:
                return p - 16
            a, b, c = z[p - 1 : p + 2]
            return p - 16 + 0.5 * (a - c) / (a - 2 * b + c)

        d = np.array([match(f) for f in frames])
        print(h, path, round(abs(np.fft.rfft(d)[h]) / 60, 3), round(np.std(d), 3))
