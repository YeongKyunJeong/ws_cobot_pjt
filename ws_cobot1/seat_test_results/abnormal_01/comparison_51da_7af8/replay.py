from pathlib import Path
import numpy as np,json,csv
root=Path(__file__).resolve().parent
files=[root.parent/(name+'.json') for name in ('7af85f4b92744b7b87896b917eac4299','51da1ff0cf5e4e149973e31ab4ce64c0')]
n,d=[json.loads(f.read_text()) for f in files]
m=np.median
def field(k):return np.array([[p[k] for p in s['points']] for s in (n,d)])
X,Y=field('x_mm'),field('y_mm')
xy=np.c_[X[0]-455,Y[0]-22.5]
edge=np.max(abs(xy),axis=1)==120
H=field('contact_base_z_mm');B=field('read_base_z_mm');K=17/(H-B)
def group(v):return np.where(edge,m(v[:,edge],1)[:,None],m(v[:,~edge],1)[:,None])
R=100*(K/group(K)-1);T=H-group(H)
from itertools import combinations
pairs=np.array([(i,j) for i,j in combinations(range(27),2) if Y[0,i]==Y[0,j]])
i,j=pairs.T
slope=m((H[:,j]-H[:,i])/(X[:,j]-X[:,i]),1)
Z=H-slope[0]*xy[:,0]; Z-=m(Z,1)[:,None]
def scale(v):return 1.4826*m(abs(v-m(v)))
sk=np.where(edge,scale(R[0,edge]),scale(R[0,~edge]))
sz=scale(Z[0])
D=np.linalg.norm(xy[:,None]-xy,axis=2)
tri=np.array([t for t in combinations(range(27),3) if max(D[i,j] for i,j in combinations(t,2))<61])
inner=(~edge[tri]).all(axis=1)
from scipy.ndimage import median_filter
assert [s['settings']['item_id'] for s in (n,d)]==[1,101]
assert all(s['status']=='COMPLETE' and len(s['points'])==27 and all(p['ok'] for p in s['points']) for s in (n,d))
assert all(n['settings'][k]==d['settings'][k] for k in n['settings'] if k!='item_id')
assert np.all(X[0]==X[1]) and np.all(Y[0]==Y[1]) and np.all(field('point_idx')==np.arange(1,28))
assert np.allclose(H-B,field('depth_mm'))
def replay_point(p,w,target):
 samples=p['samples']
 f=median_filter(np.array([s['force_n'] for s in samples]),w,mode='nearest')
 z=np.array([s['z_mm'] for s in samples])
 def cross(t):
  i=np.flatnonzero(f>=t)[0]
  return np.interp(t,f[i-1:i+1],z[i-1:i+1])
 return (target-8)/(cross(8)-cross(target))
def alt(w,target):
 v=np.array([[replay_point(p,w,target) for p in scan['points']] for scan in (n,d)])
 return 100*(v/group(v)-1)
first=alt(1,25)
smooth=alt(11,22)
# Prior soft-point hypothesis. Increase the outer threshold for its larger normal scatter.
threshold=np.where(edge,max(3.,2*sk[0]),3.)
soft=R<=-threshold
height=abs(Z)>=2.
candidate=soft|height
def ids(mask):return np.flatnonzero(mask)+1
if __name__=='__main__':
 for v in (R,first,smooth):
  print('7/18',v[:,[6,17]],'norm',ids(v[0]<=-threshold),'test',ids(v[1]<=-threshold))
 for cut in [2.5,3,3.5,4]:
  print(cut,[ids((v<=-cut)&~edge) for v in R])
 for i in range(2):
  print('base',ids((100*(K[i]/m(K[i])-1)<=-3)|(abs(H[i]-m(H[i]))>=2)))
  print('comp',ids(candidate[i]),'abs',ids(abs(R[i])>=threshold))
 with (root/'comparison.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f)
  w.writerow(['점','BASE X mm','BASE Y mm','구역','저강성 기준 감소율 %']+[f'{name} {v}' for name in ['정상','비정상'] for v in ['K N/mm','강성 편차 %','8N Z mm','높이 보정편차 mm','25N Z mm','첫 통과 기준 강성 편차 %','8~22N 평활 강성 편차 %','재검 후보']]+['동일점 강성 변화 %','동일점 8N 높이 변화 mm'])
  for t in range(27):
   row=[t+1,X[0,t],Y[0,t],'외곽' if edge[t] else '내부',round(threshold[t],4)]
   for s in range(2):
    row.extend([round(v[s,t],5) for v in [K,R,H,Z,B,first,smooth]]+['재검' if candidate[s,t] else ''])
   w.writerow(row+[round(100*(K[1,t]/K[0,t]-1),4),round(H[1,t]-H[0,t],4)])
 import matplotlib
 matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 from matplotlib.colors import LinearSegmentedColormap,TwoSlopeNorm
 from matplotlib.patches import Polygon
 plt.rcParams.update({'font.family':'Noto Sans CJK JP','axes.unicode_minus':False,'font.size':11,'text.color':'#172e42'})
 fig,axs=plt.subplots(1,3,figsize=(15,6.6))
 fig.subplots_adjust(left=.02,right=.98,top=.80,bottom=.18,wspace=.06)
 fig.text(.032,.926,'27점 비교    /    보정 후 재검 후보',fontsize=19,weight='bold')
 fig.text(.032,.87,'◆ 저강성 후보    ·    검은 삼각형은 알려준 기공 주변 세 점    ·    오른쪽 +X, 위쪽 +Y    ·    작은 숫자는 점 번호',fontsize=11)
 cmap=LinearSegmentedColormap.from_list('balance',['#a73022','#f2b394','#f9f8f4','#a4d3d6','#176280'])
 hexagon=np.array([(0,33.375),(30,14.625),(30,-14.625),(0,-33.375),(-30,-14.625),(-30,14.625)])
 for c,(ax,v,title,lim) in enumerate(zip(axs,[R[0],R[1],Z[1]],['정상 01  ·  강성 편차 (%)','비정상 101  ·  강성 편차 (%)','비정상 101  ·  8 N 높이 편차 (mm)'],[8,8,1.5])):
  norm=TwoSlopeNorm(0,-lim,lim);ax.set_aspect('equal');ax.axis('off');ax.set(xlim=(-154,154),ylim=(-156,156));ax.set_title(title,weight='bold',fontsize=14,pad=11)
  for t,((x,y),val) in enumerate(zip(xy,v)):
   col=cmap(norm(np.clip(val,-lim,lim)));ink='white' if np.dot(col[:3],[.21,.72,.07])<.54 else '#122b3b'
   ax.add_patch(Polygon(hexagon*.974+[x,y],color=col,lw=0))
   ax.text(x,y+10,('◆ ' if c<2 and soft[c,t] else '')+str(t+1),size=9,ha='center',va='center',color=ink)
   ax.text(x,y-5,format(val,'+.2f' if c==2 else '+.1f'),size=11,weight='bold',ha='center',va='center',color=ink)
  if c>0:
   for t in ([6,7,11],[16,17,21]):
    pts=xy[t];mid=pts.mean(0);ax.add_patch(Polygon(mid+.42*(pts-mid),fill=False,ec='#182436',lw=1.8))
  cb=fig.colorbar(plt.cm.ScalarMappable(norm=norm,cmap=cmap),ax=ax,orientation='horizontal',fraction=.036,pad=.035,aspect=33,ticks=[-lim,0,lim],extend='both' if c<2 else 'neither');cb.outline.set_visible(False);cb.ax.tick_params(length=0,labelsize=9)
 fig.text(.032,.052,'강성은 각 시편의 외곽·내부 중앙값 대비 변화율입니다. 높이는 정상 시편의 X 방향 기울기를 제거한 뒤 중앙값과 비교했습니다. 삼각형은 위치 표시용으로 축소했습니다.',size=11)
 fig.savefig(root/'comparison.png',dpi=150)
