from itertools import combinations
import numpy as np,csv,json
from pathlib import Path
root=Path(__file__).resolve().parent
with (root/'points.csv').open(encoding='utf-8-sig') as f:
 data=list(csv.reader(f))[1:]
def cols(*ns):return np.array([[float(r[j]) for j in ns] for r in data])
xy=cols(3,4)
h,a,b,k,l,u,j=cols(6,9,10,12,14,15,18).T
F=cols(*range(23,34))
D=np.linalg.norm(xy[:,None]-xy,axis=2)
tri=np.array([t for t in combinations(range(27),3) if max(D[i,j] for i,j in combinations(t,2))<61])
dist=150-np.max(abs(xy),axis=1)
inner=(dist[tri]>30).all(axis=1)
targets=[[7,8,12],[17,18,22]]
idx=[np.where(((tri+1)==t).all(axis=1))[0][0] for t in targets]
def rank(x,mask=inner):
 return [1+sum(x[mask]>x[i]) for i in idx]
def report(x):
 print(np.round(x[idx],3),rank(x),rank(x,~np.zeros(len(x),bool)))
# Rank each triangle by the median of its force deficits over 11 matched Z levels.
def score(v,mask):
 avg=v[tri].mean(axis=1)
 delta=100*(avg/np.median(avg[mask],axis=0)-1)
 q=np.median(delta,axis=1)
 ranks=np.array([1+sum(q[mask]<s) if ok else 0 for s,ok in zip(q,mask)])
 return q,ranks,delta
q,r,delta=score(F,inner)
allq,allr,_=score(F,np.ones(len(tri),bool))
rawq,rawr,_=score(F+cols(17),inner)
centres=xy[tri].mean(1)
with (root/'triangle_comparison.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['삼각형','중심 BASE X mm','중심 BASE Y mm','사용자 표시','전체 순위','전체 대비 %','내부 순위','내부 대비 %','공중 잔차 보정 전 내부 순위','평균 강성 N/mm','강성 범위 N/mm']+[f'내부 대비 % Z{z}' for z in range(155,144,-1)])
 for i in np.argsort(np.where(inner,r,allr+100)):
  w.writerow([' · '.join(map(str,tri[i]+1)),*np.round(centres[i]+[455,22.5],2),'기공 근처' if i in idx else '',allr[i],round(allq[i],3),r[i] or '',round(q[i],3) if inner[i] else '',rawr[i] or '',round(k[tri[i]].mean(),4),round(np.ptp(k[tri[i]]),4),*(np.round(delta[i],3) if inner[i] else ['']*11)])
print(delta[idx],r[idx],allr[idx],rawr[idx])
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from matplotlib.colors import TwoSlopeNorm,LinearSegmentedColormap
plt.rcParams.update({'font.family':'Noto Sans CJK JP','axes.unicode_minus':False,'font.size':11,'text.color':'#182f45','axes.spines.top':False,'axes.spines.right':False})
fig,(ax,bx)=plt.subplots(1,2,figsize=(12,6),gridspec_kw={'width_ratios':[1,1.07]})
fig.subplots_adjust(left=.02,right=.97,top=.79,bottom=.20,wspace=.16)
fig.text(.04,.914,'기공 주변 세 점의 힘을 함께 비교하면',size=20,weight='bold')
fig.text(.04,.86,'쿠션 101    /    같은 BASE Z에서 세 점의 평균 힘을 내부 15개 삼각형의 중앙값과 비교    /    오른쪽 +X, 위쪽 +Y',size=11)
cmap=LinearSegmentedColormap.from_list('s',['#df7450','#f7f7f4','#79bbcc']);norm=TwoSlopeNorm(0,-4,4)
for i,t in enumerate(tri):
 ax.add_patch(Polygon(xy[t],facecolor=cmap(norm(q[i])) if inner[i] else '#edf0f3',edgecolor='white',lw=1.3))
 if inner[i]:ax.text(*centres[i],f'{r[i]}위',ha='center',va='center',fontsize=10,weight='bold' if i in idx else 'normal')
for i in idx: ax.add_patch(Polygon(xy[tri[i]],fill=False,edgecolor='#9e3324',lw=2.5))
for i,(x,y) in enumerate(xy):
 ax.text(x,y,str(i+1),ha='center',va='center',color='white',size=9,bbox=dict(boxstyle='circle,pad=.23',fc='#233d53' if dist[i]>30 else '#7f8994',ec='none'))
ax.set(xlim=(-133,133),ylim=(-134,134),aspect='equal');ax.axis('off')
bx.axhline(0,color='#8192a5',lw=1)
for i in np.flatnonzero(inner):
 if i not in idx and r[i]!=1:bx.plot(range(155,144,-1),delta[i],color='#dae0e6',lw=1)
for i,c,ls in zip([np.argmin(np.where(inner,q,np.inf)),*idx],['#536479','#b3381b','#086e87'],['--','-','-']):
 bx.plot(range(155,144,-1),delta[i],lw=2,ls=ls,color=c,marker='o',ms=3,label='·'.join(map(str,tri[i]+1))+f'    {q[i]:+.2f}%')
bx.set(xlim=(155.3,144.7),xlabel='BASE Z (mm)',ylabel='같은 높이에서 힘 차이 (%)',xticks=range(155,144,-2))
bx.legend(loc='lower center',bbox_to_anchor=(.5,-.28),frameon=False,ncol=3,fontsize=9,handlelength=1.4,columnspacing=1)
fig.text(.055,.072,'붉은 테두리 = 알려준 기공 구역    /    회색 = 외곽을 포함한 삼각형',size=10)
fig.savefig(root/'triangles.png',dpi=170)
print('all below',tri[inner & (delta<0).all(1)]+1)
