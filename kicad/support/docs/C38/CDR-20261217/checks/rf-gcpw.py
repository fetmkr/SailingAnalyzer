"""Symmetric 2-D electrostatic GCPW model, lengths in mm. Numpy, Scipy."""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
import math
def mesh(points,step,outer=4):
    # align material interfaces and grade the grid towards each corner
    xp=np.unique(points)
    A=[0.]
    for a,b in zip(xp,xp[1:]):
        n=max(4,int(np.ceil((b-a)/step)))
        A.extend(a+(b-a)*(.5-.5*np.cos(np.linspace(0,np.pi,n+1)[1:])))
    d=step*.12
    while A[-1]<outer:
        A.append(A[-1]+d)
        d*=1.16
    return np.array(A)
def solve(w=.30,g=.20,h=.20,t=.04,er=4.15,em=3.5,m=.012,floor=.012,step=.003,outer=4,side=1.2):
    # x=0 is center, y=0 is top surface of L2. Natural open side at finite distance.
    a=w/2;b=a+g
    x=mesh([0,a,a+m,b-m,b,b+.1],step,outer)
    if b+side<outer:
        x=np.union1d(x,[b+side,b+side+m])
    y=mesh([0,h,h+floor,h+t,h+t+m],step,outer)
    xx,yy=np.meshgrid(x,y);N=xx.size
    on=(yy>=h-1e-10)&(yy<=h+t+1e-10)
    metal=on&(xx<=a+1e-10)
    fixed=metal|(yy==0)|(on&(xx>=b-1e-10)&(xx<=b+side+1e-10))
    X,Y=np.meshgrid((x[1:]+x[:-1])/2,(y[1:]+y[:-1])/2)
    mask=(Y<h+floor)|((Y<h+t+m)&((X<a+m)|((X>b-m)&(X<b+side+m))))
    eps=np.where(Y<h,er,np.where(mask,em,1.))
    hx,hy=np.meshgrid(np.diff(x),np.diff(y))
    nodes=np.arange(N).reshape(xx.shape)
    u=np.hstack([nodes[:,:-1].ravel(),nodes[:-1,:].ravel()])
    v=np.hstack([nodes[:,1:].ravel(),nodes[1:,:].ravel()])
    def capacitance(ep):
        def pairs(G,d):
            z=np.zeros_like(G.take(indices=[0],axis=d))
            return (np.concatenate((z,G),d)+np.concatenate((G,z),d)).ravel()*.5
        c=np.hstack((pairs(ep*hy/hx,0),pairs(ep*hx/hy,1)))
        A=coo_matrix((np.hstack([c,c,-c,-c]),(np.hstack([u,v,u,v]),np.hstack([u,v,v,u]))),shape=(N,N)).tocsr()
        phi=metal.astype(float).ravel()
        free=np.flatnonzero(~fixed.ravel())
        phi[free]=spsolve(A[free][:,free],-(A@phi)[free])
        return 2*8.8541878128e-12*np.sum(c*(phi[u]-phi[v])**2)
    C0=capacitance(1.); C=capacitance(eps)
    return 1/(299792458.*math.sqrt(C*C0)),C*1e12,C0*1e12,C/C0
if __name__=='__main__':
    from scipy.optimize import brentq
    root=brentq(lambda w:solve(w=w,step=.003)[0]-50.,.27,.34,xtol=.000002)
    print('Root for 50 ohms (mm, step=.003)', round(root,6))
    for label, p in [
        ('nominal',{}), ('coarser',dict(step=.005)), ('finer',dict(step=.002)), ('open boundary',dict(outer=9.)),
        ('Dk 3.90',dict(er=3.90)), ('Dk 4.60',dict(er=4.60)), ('Dk 4.00',dict(er=4.0)), ('Dk 4.40',dict(er=4.4)),
        ('gap mask .020',dict(floor=.02)), ('gap mask .030',dict(floor=.03)), ('no mask',dict(em=1)), ('infinite side',dict(side=8.)),
        ('narrow side',dict(side=.35)), ('thinner dielectric',dict(h=.18)), ('thicker dielectric',dict(h=.22)),
        ('narrow track fixed ground',dict(w=.28,g=.21)),('wide track fixed ground',dict(w=.32,g=.19)),
        ('gap .18',dict(g=.18)), ('gap .22',dict(g=.22)), ('no mask & wide gaps',dict(em=1,g=2.,step=.012))]:
        z,c,c0,eff=solve(**p)
        print(f'{label:28s} Z={z:7.3f} ohm, C={c:.4f} pF/m, C0={c0:.4f} pF/m, effective Dk={eff:.4f}')
