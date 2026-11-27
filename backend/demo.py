"""Generate the project-owned synthetic codec/workflow fixture (no real animal labels)."""
import wave
from pathlib import Path
import numpy as np

def generate(path):
    rate = 32000
    t = np.arange(rate*8)/rate
    rng = np.random.default_rng(472)
    x = rng.normal(0,.002,t.size)
    for start in (1.2,1.8,3.3,3.75,5.4,6.2):
        local = t-start
        keep = (local>=0)&(local<.45)
        z = local[keep]
        x[keep] += .18*np.sin(2*np.pi*(900*z+1600*z*z))*np.sin(np.pi*z/.45)**2
    path = Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    with wave.open(str(path),"wb") as handle:
        handle.setparams((1,2,rate,0,"NONE","not compressed"))
        handle.writeframes((x*32767).astype("<i2").tobytes())

if __name__ == "__main__":
    import sys
    generate(sys.argv[1])
