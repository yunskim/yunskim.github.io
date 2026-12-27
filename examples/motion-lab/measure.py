"""Build the note's brightness probes from our decoded synthetic frames."""
from pathlib import Path
import base64
import numpy as np
import cv2

folder = Path(__file__).resolve().parent
video = cv2.VideoCapture(str(folder/'plant-input.mp4'))
frames = []
while True:
    ok, frame = video.read()
    if not ok:
        break
    frames.append(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY))
video.release()
pixels = np.stack(frames)
assert pixels.shape == (120,450,800)
# 120 source samples per second, encoded for playback at 15 fps.
# Take the pixel with the strongest response at either frequency in each tile.
magnitude = np.abs(np.exp(-2j*np.pi*np.outer([10,20],np.arange(120))/120)
                   @ pixels.reshape(120,-1))/60
tiles = pixels.reshape(120,18,25,32,25).transpose(1,3,2,4,0).reshape(576,625,120)
power = magnitude.max(0).reshape(18,25,32,25).transpose(0,2,1,3).reshape(576,625)
index = power.argmax(1)
samples = tiles[np.arange(576),index]
peaks = np.abs(np.fft.rfft(samples,axis=1))[:,[10,20]]/60
for j, tile in enumerate(peaks.argmax(0)):
    print(j, tile, tile%32, tile//32, peaks[tile])
    assert peaks[tile,j]>5*peaks[tile,1-j]
encoded = base64.b64encode(samples.tobytes()).decode()
(folder/'probes.js').write_text('window.pumpProbes="'+encoded+'";\n')
