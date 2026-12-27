"""Synthetic pump skid. Run in a fresh directory with numpy, opencv-python
and FFmpeg with libx264. Coordinates are pixels, not calibrated distances.
"""
import subprocess
import cv2 as cv
import numpy as np

W,H = 800,450
img = np.zeros((H,W,3),np.uint8)
def color(h):
    return tuple(bytes.fromhex(h)[::-1])
def box(x,y,r,b,c):
    cv.rectangle(img,(x,y),(r,b),color(c),-1)
def line(x,y,r,b,c,w=1):
    cv.line(img,(x,y),(r,b),color(c),w,cv.LINE_AA)
def disc(x,y,r,c):
    cv.circle(img,(x,y),r,color(c),-1,cv.LINE_AA)
def metal(x,y,r,b,c,vertical=False):
    n = (r-x if vertical else b-y)+1
    t = np.linspace(0,1,n)
    light = .56+.41*np.sin(np.pi*t)+.30*np.exp(-((t-.27)/.12)**2)-.12*t
    strip = np.clip(light[:,None]*color(c),0,255)
    img[y:b+1,x:r+1] = strip[None,:,:] if vertical else strip[:,None,:]
def bolt(x,y):
    for dx,dy,r,c in [(1,2,6,'102830'),(0,0,5,'cbd8cd'),(0,1,4,'71878a'),(0,0,2,'253b41')]:
        disc(x+dx,y+dy,r,c)
def label(s,x,y,c='f3f3db',size=.65):
    cv.putText(img,s,(x,y),cv.FONT_HERSHEY_DUPLEX,size,color(c),1,cv.LINE_AA)

box(0,0,799,449,'122a32')
for i in range(0,800,40):
    line(i,0,i,410,'1b3841')
for i in range(0,410,40):
    line(0,i,799,i,'1b3841')
box(0,366,799,449,'0e2229')
label('SIMULATION    /    P-01',26,35,'a9c8c4',.55)
# Steel base, concrete plinth and anchor studs.
box(44,370,751,398,'596866')
box(44,370,751,374,'99aaa2')
box(58,327,737,369,'213e48')
for y in [327,361]:
    box(56,y,740,y+7,'748b8d')
    line(56,y,740,y,'c3cfc2',2)
for x in [74,160,316,454,615,718]:
    bolt(x,348)
# Motor with ventilation grille, cooling ribs, terminal box and isolators.
for x in [113,284,491,575]:
    box(x,274,x+39,311,'236369')
    box(x-10,305,x+49,314,'509b95')
    box(x-7,315,x+46,326,'0a1c21')
    line(x-4,319,x+42,319,'58716f',2)
metal(309,220,485,249,'c5d0ca')
metal(66,173,133,295,'468c90')
for x in range(74,111,7):
    line(x,190,x,278,'123b45',3)
metal(111,156,321,304,'379b98')
for y in range(166,301,10):
    line(126,y,302,y,'164853',5)
    line(126,y-2,302,y-2,'75b9ac',2)
for x in [108,308,331]:
    metal(x,155,x+12,304,'42878c')
    for y in [174,284]:bolt(x+6,y)
metal(169,127,258,163,'338a8d',True)
box(164,123,264,132,'6ab4a9')
box(188,210,249,249,'102f37')
label('M',206,241,'d9e9d9',1.1)
# Coupling guard.
metal(360,207,443,267,'e69837')
for x in range(369,441,9):
    line(x,220,x,252,'864721',3)
# Pump inlet and discharge with a long flexible span.
metal(589,210,799,259,'a9c1bf')
metal(515,84,565,201,'abc0bc',True)
for r in range(25,0,-1):
    cv.ellipse(img,(577,99),(37+r,37+r),0,180,270,color('779296'),2,cv.LINE_AA)
    cv.ellipse(img,(577,99),(37-r,37-r),0,180,270,color('779296'),2,cv.LINE_AA)
metal(514,98,566,120,'abc0bc',True)
metal(576,36,799,88,'abc0bc')
for x,y in [(642,234),(663,234),(705,62),(725,62)]:
    metal(x,y-42,x+14,y+42,'729197')
    for j in [-32,32]:bolt(x+7,y+j)
for y in [117,139]:
    metal(495,y,586,y+13,'6a999a',True)
    for x in [506,575]:bolt(x,y+6)
for r,c in [(89,'122e38'),(86,'7dc1b6'),(82,'26636a'),(71,'143d48'),(68,'509b97'),(57,'245d64'),(38,'6fb9aa'),(34,'244e58')]:
    disc(542,234,r,c)
for a in np.arange(12)*np.pi/6:
    bolt(round(542+76*np.cos(a)),round(234+76*np.sin(a)))
label('P',531,245,'daebdd',1)
for x,y,s in [(215,82,'A'),(437,63,'B')]:
    disc(x,y,18,'ffb252')
    label(s,x-9,y+9,'132a32',.78)
line(215,101,215,110,'ffb252',2)
line(457,63,495,63,'ffb252',2)
for x,y in [(515,62),(343,186)]:
    line(x-18,y,x+18,y,'ffb050',2)
    line(x,y-6,x,y+6,'ffb050',2)
label('A   MOTOR',104,431,'ffcb82')
label('B   DISCHARGE PIPE',450,431,'ffcb82')

# Smoothly constrained motion. The housing settles to zero at the base.
# Deflection of the discharge bend goes to zero at both connections.
Y,X = np.indices((H,W),dtype=np.float32)
def ramp(x):
    t = np.clip(x,0,1)
    return t*t*(3-2*t)
A = ramp((X-42)/21)*ramp((407-X)/64)*ramp((Y-108)/14)*ramp((327-Y)/59)
B = ramp((X-490)/21)*ramp((706-X)/125)*ramp((152-Y)/63)
t = np.arange(120)/120
a = .60*np.sin(2*np.pi*10*t)
b = .48*np.sin(2*np.pi*20*t)
def selected(v,hz):
    z = np.fft.rfft(v)
    z[np.arange(len(z))!=hz] = 0
    return np.fft.irfft(z)
for tag,bands in [('input',()),('10',(10,)),('20',(20,)),('both',(10,20))]:
    u,v = [s+19*sum(selected(s,h) for h in bands) for s in (a,b)]
    np.testing.assert_allclose(u,a*(20 if 10 in bands else 1),atol=1e-10)
    np.testing.assert_allclose(v,b*(20 if 20 in bands else 1),atol=1e-10)
    command = ['ffmpeg','-v','error','-n','-f','rawvideo','-pix_fmt','bgr24',
               '-s','800x450','-r','15','-i','-','-c:v','libx264','-crf','14',
               '-pix_fmt','yuv420p','-movflags','+faststart','plant-'+tag+'.mp4']
    with subprocess.Popen(command,stdin=subprocess.PIPE) as proc:
        for dx,dy in zip(u,v):
            frame = cv.remap(img,X-A*float(dx),Y-B*float(dy),cv.INTER_CUBIC)
            proc.stdin.write(frame.tobytes())
    if proc.returncode:
        raise RuntimeError(tag)
