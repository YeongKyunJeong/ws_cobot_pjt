import json, numpy as np, csv
from pathlib import Path
from scipy.spatial.distance import cdist
from scipy.ndimage import median_filter
root=Path(__file__).resolve().parent
d=json.loads((root.parent/'51da1ff0cf5e4e149973e31ab4ce64c0.json').read_text())
ps=d['points']
assert len(ps)==27 and all(p['ok'] for p in ps)
xy=np.array([[p['x_mm']-455,p['y_mm']-22.5] for p in ps])
edge=np.max(abs(xy),axis=1)==120
def fit(z,f,end):
 # Estimate onset by fitting a drifting baseline and a steeper linear loading branch.
 bins=np.arange(end,172.51,.25)
 y=np.array([np.median(f[abs(z-v)<=.125]) for v in bins])
 m=np.isfinite(y);z=bins[m];y=y[m]
 def loss(h):
  X=np.stack([np.ones_like(z),172-z,np.maximum(0,h-z)],axis=1)
  b=np.linalg.lstsq(X,y,rcond=None)[0]
  return np.mean((y-X@b)**2)
 hs=np.arange(161,170.01,.05)
 return hs[np.argmin([loss(h) for h in hs])]
rows=[]; curves=[]
for p in ps:
 s=p['samples'];z=np.array([i['z_mm'] for i in s]);f=np.array([i['force_z_raw_n'] for i in s])-p['baseline_fz_n']
 f=median_filter(f,11,mode='nearest')
 def cross(t):
  i=np.where(f>=t)[0][0]
  return np.interp(t,f[i-1:i+1],z[i-1:i+1])
 a,b=p['contact_base_z_mm'],p['read_base_z_mm']
 c,e,g=map(cross,[8,15,22])
 h=[fit(z,f,end) for end in (158,159,160)]
 rows.append([h[1],np.ptp(h),a,b,17/(a-b),7/(c-e),7/(e-g),14/(c-g),np.median(f[(z>169)&(z<172)])])
 curves.append((z,f))
H,S,A,B,K,L,U,M,O=np.array(rows).T
D=cdist(xy,xy);near=(D>0)&(D<61)
def rel(v):return np.array([100*(x/np.median(v[(edge==edge[i])&(np.arange(27)!=i)])-1) for i,x in enumerate(v)])
def diff(v):return np.array([x-np.median(v[(edge==edge[i])&(np.arange(27)!=i)]) for i,x in enumerate(v)])
R=rel(K);Q=diff(B);V=diff(H)
T=np.arange(155,144,-1)
F=np.array([[np.median(f[abs(z-t)<.25]) for t in T] for z,f in curves])-O[:,None]
def peers(i):return (edge==edge[i])&(np.arange(len(ps))!=i)
W=np.array([100*(x/np.median(F[peers(i)],axis=0)-1) for i,x in enumerate(F)])
J=np.median(W,axis=1)
def robust(v):
 r=np.zeros_like(v)
 for mask in (edge,~edge):
  x=v[mask];m=np.median(x);r[mask]=(x-m)/(1.4826*np.median(abs(x-m)))
 return r
flag=(robust(J)<=-3)|(robust(K)<=-3)
with (root/'points.csv').open('w',encoding='utf-8-sig',newline='') as out:
 w=csv.writer(out)
 w.writerow('점,BASE X mm,BASE Y mm,중심 X mm,중심 Y mm,구분,접촉 추정 Z mm,상대 표면 높이 mm,접촉 추정 구간별 범위폭 mm,8N Z mm,25N Z mm,압입량 mm,강성 N/mm,강성 편차 %,8~15N 강성 N/mm (필터),15~22N 강성 N/mm (필터),8~22N 강성 N/mm (필터),공중 잔차 N,동일 Z 힘 편차 중앙값 %,강성 robust z,힘 robust z,재검 후보,샘플 수'.split(',')+[f'보정 힘 N @ Z{t}' for t in T])
 for i,p in enumerate(ps):
  w.writerow([i+1,p['x_mm'],p['y_mm'],*xy[i],'외곽' if edge[i] else '내부',*np.round([H[i],H[i]-np.median(H),S[i],A[i],B[i],A[i]-B[i],K[i],R[i],L[i],U[i],M[i],O[i],J[i],robust(K)[i],robust(J)[i]],4),'재검' if flag[i] else '',len(p['samples']),*np.round(F[i],4)])
print('flags',np.where(flag)[0]+1,robust(J)[0],robust(K)[4])
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap,TwoSlopeNorm
from matplotlib.patches import Polygon
plt.rcParams.update({'font.family':'Noto Sans CJK JP','axes.unicode_minus':False,'font.size':11,'text.color':'#172e42','axes.labelcolor':'#172e42','axes.spines.top':False,'axes.spines.right':False})
cmap=LinearSegmentedColormap.from_list('balance',['#aa3621','#fad0ad','#faf9f4','#a2dadc','#146583'])
fig,axs=plt.subplots(1,3,figsize=(15,6.5))
fig.subplots_adjust(left=.02,right=.98,top=.81,bottom=.17,wspace=.06)
fig.text(.032,.93,'쿠션 101   /   27점 압입 검사',fontsize=20,weight='bold')
fig.text(.032,.882,'2026.12.16   18:37     •     오른쪽 +X, 위쪽 +Y     •     작은 숫자는 측정점 번호, ◆는 재검 후보',fontsize=11)
hexagon=np.array([(0,33.375),(30,14.625),(30,-14.625),(0,-33.375),(-30,-14.625),(-30,14.625)])
for ax,v,title,fmt,lim in zip(axs,[H-np.median(H),K,J],['추정 표면 높이 차이  (mm)','8~25 N 강성  (N/mm)','동일 높이에서의 힘 차이  (%)'],['+.2f','.3f','+.1f'],[(-2,0,1),(1.18,1.31,1.47),(-25,0,15)]):
 norm=TwoSlopeNorm(lim[1],lim[0],lim[2]);ax.set_aspect('equal');ax.axis('off');ax.set(xlim=(-154,154),ylim=(-156,156));ax.set_title(title,weight='bold',fontsize=14,pad=11)
 for i,((x,y),val) in enumerate(zip(xy,v)):
  col=cmap(norm(val));ink='white' if np.dot(col[:3],[.21,.72,.07])<.53 else '#122b3b'
  ax.add_patch(Polygon(hexagon*.974+[x,y],color=col,lw=0))
  ax.text(x,y+10,('◆ ' if flag[i] else '')+str(i+1),size=9,ha='center',va='center',color=ink)
  ax.text(x,y-5,format(val,fmt),size=11,weight='bold',ha='center',va='center',color=ink)
 cb=fig.colorbar(plt.cm.ScalarMappable(norm=norm,cmap=cmap),ax=ax,orientation='horizontal',fraction=.036,pad=.035,aspect=33,ticks=lim);cb.outline.set_visible(False);cb.ax.tick_params(length=0,labelsize=9)
fig.text(.032,.05,'표면 높이는 접촉 추정 Z의 중앙값 166.20 mm 기준입니다.  힘 차이는 Z 155~145 mm에서 외곽과 내부를 나눠 비교했습니다.  도마 높이 미측정으로 절대 두께는 알 수 없습니다.',size=11)
fig.savefig(root/'maps.png',dpi=160)
fig,axs=plt.subplots(1,2,figsize=(12,5.3));fig.subplots_adjust(left=.075,right=.98,bottom=.18,top=.79,wspace=.2)
fig.text(.07,.91,'외곽 13점의 하강 곡선    /    1번과 5번 비교',fontsize=18,weight='bold')
for j,ax in enumerate(axs):
 for i in np.flatnonzero(edge):
  z,f=curves[i];color={0:'#c04424',4:'#006e86'}.get(i,'#bbc7d0')
  ax.plot(z if j==0 else A[i]-z,f if j==0 else f-8,c=color,lw=2 if flag[i] else 1,zorder=5 if flag[i] else 1,label=f'{i+1}번' if flag[i] else ('다른 외곽점' if i==1 else None))
 ax.set(xlim=(173,139) if not j else (0,15),ylim=(-.2,26) if not j else (0,18),xlabel='BASE Z (mm)' if not j else '8 N 이후 압입량 (mm)',ylabel='상대 외력 (N)' if not j else '8 N 이후 추가 힘 (N)')
 ax.set_title(['같은 높이에서 1번의 힘이 낮음','8 N부터 정렬하면 5번의 최종 압입량이 가장 큼'][j],fontsize=13,pad=10)
 ax.grid(alpha=.18);ax.legend(frameon=False,loc='upper left')
fig.savefig(root/'curves.png',dpi=160)
