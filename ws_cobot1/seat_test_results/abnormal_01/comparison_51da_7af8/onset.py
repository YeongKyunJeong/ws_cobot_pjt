"""Offline comparison of contact indicators on the two 27-point scans."""
from replay import n,d,np,root,xy,H,slope,csv
points=n['points']+d['points']
z=np.arange(173,151,-.25)
def bin_force(point):
 samples=point['samples']
 zz=np.array([s['z_mm'] for s in samples])
 ff=np.array([s['force_z_raw_n'] for s in samples])-point['baseline_fz_n']
 return [np.median(ff[(zz>=v-.125)&(zz<v+.125)]) for v in z]
f=np.array([bin_force(p) for p in points])
assert np.isfinite(f).all()
air=(z<=172)&(z>=169)
base=np.median(f[:,air],axis=1)
g=f-base[:,None]
def stats(x):
 x=x.reshape(2,27)
 return np.round([*np.median(x,axis=1),*np.ptp(x,axis=1),*np.ptp(x-slope[0]*xy[:,0],axis=1)],3)
def cross(data,t):
 out=[]
 for row in data:
  i=np.flatnonzero(row>=t)[0]
  out.append(np.interp(t,row[i-1:i+1],z[i-1:i+1]) if i else np.nan)
 return np.array(out)
def evaluate(data,t,step=.2,fit=.95):
 h=cross(data,t)
 w=np.arange(0,3.001,.25)
 samples=np.array([np.interp(v-w,z[::-1],row[::-1]) for v,row in zip(h,data)])
 coef=np.polyfit(w,samples.T,1)
 residual=samples-(coef[0,:,None]*w+coef[1,:,None])
 r2=1-(residual**2).sum(1)/((samples-samples.mean(1)[:,None])**2).sum(1)
 gain=np.diff(samples[:,::4],axis=1).min(axis=1)
 return h,(gain>=step)&(r2>=fit),coef[0],r2,gain
def rising(row,step=.2,fit=.95):
 windows=np.lib.stride_tricks.sliding_window_view(row,13)
 gain=np.diff(windows[:,::4],axis=1).min(1)
 w=np.arange(13)*.25-1.5
 b=(windows@w)/(w@w)
 r2=b**2*(w@w)/np.sum((windows-windows.mean(1)[:,None])**2,1)
 i=np.flatnonzero((gain>=step)&(r2>=fit))[0]
 return z[i],row[i],r2[i],b[i]
on=np.array([rising(row) for row in g])
if __name__=='__main__':
 checks=[('기존 상대힘',f,t) for t in [2,2.5,3,4,5]]+[('잔차 보정',g,t) for t in [.5,.75,1,1.5,2,2.5,3,4]]
 with (root/'onset_results.csv').open('w',encoding='utf-8-sig',newline='') as out:
  w=csv.writer(out)
  w.writerow(['시편','점','공중 잔차 N','첫 연속 상승 구간 시작 Z','시작 상대힘 N','기준 방식','기준 N','교차 Z mm','지속 상승 여부','이후 3mm 기울기 N/mm','R2','1mm당 최소 증가 N','X기울기 보정 후 Z mm','기존 8N Z mm'])
  for label,data,t in checks:
   h,ok,k,r,q=evaluate(data,t)
   for i,p in enumerate(points):
    w.writerow([p['item_id'],p['point_idx'],*np.round([base[i],on[i,0],on[i,1]+base[i]],5),label,t,round(h[i],5),int(ok[i]),*np.round([k[i],r[i],q[i],h[i]-slope[0]*xy[i%27,0],H.flat[i]],5)])
   print(label,t,ok.sum(),stats(h)[-2:])
