# -*- coding: utf-8 -*-
import numpy as np
D="C:/Users/user/AppData/Local/Temp/claude/87dbf724cecb6914/d723d676-d380-4053-8f22-f2f16b26e670/scratchpad/tim1/"
def load(fn):
    xs,ys,ts=[],[],[]
    with open(D+fn) as f:
        next(f); next(f)
        for ln in f:
            p=ln.split()
            if len(p)<4: continue
            t=p[3]
            if 'nan' in t.lower(): continue
            xs.append(float(p[0])); ys.append(float(p[1])); ts.append(float(t))
    return np.array(xs),np.array(ys),np.array(ts)
xb,yb,tb=load("T_TIM1_bottom_lidless.fld")
xt,yt,tt=load("T_TIM1_top_lidless.fld")
print("bottom pts=%d  Tmax=%.3f Tmin=%.3f mean=%.3f"%(len(tb),tb.max(),tb.min(),tb.mean()))
print("top    pts=%d  Tmax=%.3f Tmin=%.3f mean=%.3f"%(len(tt),tt.max(),tt.min(),tt.mean()))
# hotspot: bottom max location
i=tb.argmax()
hx,hy=xb[i],yb[i]
print("bottom hotspot at x=%.2f y=%.2f  T=%.3f"%(hx,hy,tb[i]))
# top T at same xy
jt=np.argmin((xt-hx)**2+(yt-hy)**2)
print("top    at same xy x=%.2f y=%.2f  T=%.3f"%(xt[jt],yt[jt],tt[jt]))
print("=> TIM1 vertical drop at hotspot (bottom-top) = %.3f C"%(tb[i]-tt[jt]))
# also area-mean vertical drop (grid aligned, same ordering)
if len(tb)==len(tt) and np.allclose(xb,xt) and np.allclose(yb,yt):
    dz=tb-tt
    print("grids aligned. mean vert drop=%.3f  max=%.3f  at-hotspot=%.3f"%(dz.mean(),dz.max(),dz[i]))
else:
    print("grids not aligned - using nearest")
# convection side: top Tmax - ambient
print("TIM1 top Tmax - 20 (conv+spread) = %.3f"%(tt.max()-20))
