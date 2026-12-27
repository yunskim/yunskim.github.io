"""Run in an empty directory with Python, NumPy and ffmpeg (libx264).
Input: 2 seconds at 60 fps. Playback: 15 fps. No external media needed.
"""
import subprocess
import numpy as np

t = np.arange(120) / 60
a = .5 * np.sin(2*np.pi*3.5*t)
b = .25 * np.sin(2*np.pi*5*t)
d = a + b
x = np.arange(320)
k = 2*np.pi/48
wave = np.cos(k*(x[None,:]-160-d[:,None]))

def band(signal, index):
    spectrum = np.fft.rfft(signal, axis=0)
    selected = np.zeros_like(spectrum)
    selected[index] = spectrum[index]
    return np.fft.irfft(selected, n=len(t), axis=0)

# Phase of the fundamental measured over six complete periods.
z = wave[:,16:304] @ np.exp(-1j*k*(x[16:304]-160))
position = -np.unwrap(np.angle(z))/k
np.testing.assert_allclose(position, d, atol=1e-10)

def tile(row):
    # Stationary scale outside the vibrating stripe pattern.
    out = np.full((192,320,3), [19,42,50], dtype=np.uint8)
    v = np.clip((row+1)/2,0,1)
    out[28:164] = [17,61,75]+v[:,None]*[206,178,146]
    for i in range(0,320,4):
        h = 12 if i%16==0 else 5
        out[26-h:26,i] = out[166:166+h,i] = [157,189,185]
    out[4:44,159:161] = out[148:188,159:161] = [255,144,69]
    return out

def encode(name, rows):
    w = 320*len(rows)
    cmd = ['ffmpeg','-v','error','-n','-f','rawvideo','-pix_fmt','rgb24',
           '-s',f'{w}x192','-r','15','-i','-','-c:v','libx264','-crf','12',
           '-pix_fmt','yuv420p','-movflags','+faststart',name+'.mp4']
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for frame in zip(*rows):
            proc.stdin.write(np.hstack([tile(r) for r in frame]).tobytes())
    if proc.returncode:
        raise RuntimeError(name)

encode('input',[wave])
for label,index,component in [('35',7,a),('50',10,b)]:
    shift = band(position,index)
    np.testing.assert_allclose(shift,component,atol=1e-10)
    for gain in (5,10):
        phase = np.cos(k*(x[None,:]-160-(position+(gain-1)*shift)[:,None]))
        linear = wave+(gain-1)*band(wave,index)
        for method,result in [('phase',phase),('linear',linear)]:
            encode(f'{method}-{label}-{gain}',[wave,result])
