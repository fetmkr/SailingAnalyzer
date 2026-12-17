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
    a=g/2;b=a+w
    x=mesh([0,a-m,a,b,b+m,b+.2],step,outer)
    if b+side<outer:
        x=np.union1d(x,[b+side,b+side+m])
    y=mesh([0,h,h+floor,h+t,h+t+m],step,outer)
    xx,yy=np.meshgrid(x,y);N=xx.size
    on=(yy>=h-1e-10)&(yy<=h+t+1e-10)
    metal=on&(xx>=a-1e-10)&(xx<=b+1e-10)
    fixed=metal|(yy==0)|(xx==0)
    X,Y=np.meshgrid((x[1:]+x[:-1])/2,(y[1:]+y[:-1])/2)
    mask=(Y<h+floor)|((Y<h+t+m)&((X>a-m)&(X<b+m)))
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
        return 8.8541878128e-12*np.sum(c*(phi[u]-phi[v])**2)
    C0=capacitance(1.); C=capacitance(eps)
    return 2/(299792458.*math.sqrt(C*C0)),C*1e12,C0*1e12,C/C0

for step in [.008,.005,.003]:
 print(step,'straight',solve(w=.2,g=.25,step=step),'diagonal',solve(w=.2,g=.25962,step=step))
for w in [.21,.22,.23,.24,.25,.26,.27,.28,.29,.30,.31]:
 print(w,solve(w=w,g=.25,step=.005)[0])
from scipy.optimize import brentq
print("w @90 ohm, fixed gap .25 mm for model only:",brentq(lambda w:solve(w=w,g=.25,step=.004)[0]-90,.21,.4))
