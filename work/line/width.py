"""direct stroke-width measurement on straight mid-sections, at several thresholds"""
import json,sys,numpy as np;sys.path.insert(0,'../../tools')
import compare;from scipy.ndimage import map_coordinates
from ink import load
import cv2
IM='../../sources/img/04_header.png';Z,_,_=load()
F=json.load(open('fit_cal.json'));out={}
for lid,box,line in(('1',[26,36,683,111],1),('2',[35,158,744,228],2)):
    s=compare.analyse_source(IM,box);print('compare.py ink/bg (BGR)',s['ink'],s['bg'],'ink luma above bg',float((s['ink']-s['bg'])@[.114,.587,.299]))
    amp=float((s['ink']-s['bg'])@[.114,.587,.299])
    for f in F:
        if f['line']!=line:continue
        for st in f['strokes']:
            P=[p for p in st if p!='Z'];n=len(P)
            for i in range(n if st[-1]=='Z' else n-1):
                a,b=np.array(P[i][:2]),np.array(P[(i+1)%n][:2]);L=np.hypot(*(b-a))
                if L<13:continue
                d=(b-a)/L;nn=np.array([-d[1],d[0]]);kind='V' if abs(d[1])>.8 else 'H'
                for t in np.arange(6.5,L-6.4,1):
                    c=a+d*t;o=np.arange(-6,6.01,.05);pr=map_coordinates(Z,[c[1]+o*nn[1],c[0]+o*nn[0]],order=3)
                    mid=120
                    for th in(.4,.5,.6):
                        T=th*amp
                        if pr[mid]<T:continue
                        i0=mid
                        while i0>0 and pr[i0]>T:i0-=1
                        i1=mid
                        while i1<240 and pr[i1]>T:i1+=1
                        w=(i1-i0-1)*.05
                        if w<8 and i0>0 and i1<240: out.setdefault(('init' if '.init' in f['name'] else 'pa' if f['name'].startswith('pa') else 'reg',kind,th),[]).append(w)
                        if '-v' in sys.argv and th==.5: out.setdefault((f['inst'],f['name'],''),[]).append(w)
for k,v in sorted(out.items(),key=str):print(k,'median %.2f  IQR %.2f-%.2f n%d  -> %.0f u'%(np.median(v),*np.percentile(v,[25,75]),len(v),np.median(v)*18.15))
