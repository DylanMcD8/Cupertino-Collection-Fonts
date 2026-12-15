from base import *
import pathops
names=list(fonts)
cuts={'C':[(1,2),(-1,0)],'c':[(1,2),(-1,0)],'e':[(1,2)],'a':[(-2,-1)],'g':[(-1,0)],'S':[(1,2),(-1,0)],'s':[(1,2),(-1,0)],'9':[(-1,0)],'6':[(-1,0)],'3':[(3,4),(-1,0)]}
widths={'C':(234,332,391),'c':(222,310,363),'e':(213,293,344),'a':(212,294,345),'g':(222,309,361),'S':(231,324,380),'s':(217,300,352),'9':(218,305,356),'6':(218,305,356),'3':(221,310,364)}
def terminal(p,c,w):
    k=corners(p)
    q=p.copy()
    for i,j in cuts[c]:
        a,b=k[i],k[j]
        assert b==(a+1)%len(p)
        u=p[b]-p[a];d=np.linalg.norm(u);u/=d
        delta=widths[c][names.index(w)]-d
        assert 15<delta<108
        for idx,sign in [(a,-1),(b,1)]:
            # Move along the existing cut, tapering smoothly back into the bowl.
            ids=(idx+sign*np.arange(len(p)))%len(p)
            along=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[ids],axis=0),axis=1))]
            extent={'C':620,'c':434,'S':487,'s':373,'e':401,'a':396,'g':410,'9':438,'6':438,'3':455}[c]
            t=np.minimum(along/extent,1.)
            q[ids]+=sign*(delta*.5)*(1-t*t*(3-2*t))[:,None]*u
    return q
def path(contours):
    shape=pathops.Path()
    for p in contours:
        shape.moveTo(*p[0])
        for x,y in p[1:]:shape.lineTo(x,y)
        shape.close()
    shape.fillType=pathops.FillType.EVEN_ODD
    shape.simplify(clockwise=True)
    return shape
def unpack(shape):
    return [np.array(g.points) for g in shape.contours]
def buildQ(w):
    # Join the SF diagonal to the blended O, retaining the SF tip and crossbar angle.
    a,b=raw(w,'Q')
    tail=[]
    for r,sg in zip(b,[1,-1]):
        p=r[:,:2]
        p=p[np.linalg.norm(p-np.roll(p,1,axis=0),axis=1)>1]
        u=p[corners(p)]
        tail.extend(u[np.argsort(sg*u[:,1])[:2]][np.argsort(sg*u[np.argsort(sg*u[:,1])[:2],0])])
    _,ring=original(w,'O')
    result=pathops.op(path(ring),path([np.array(tail)]),pathops.PathOp.UNION,clockwise=True)
    return unpack(result)
def build5(w,p):
    # Replace the two-part corner with one angled cut, then flow into the original bottom.
    k=[i for i in corners(p) if 70<i<115]
    i=k[0]
    j=np.argmin(np.where(np.arange(len(p))>k[-1],p[:,1],np.inf))
    u=p[i]-np.array([.842,.54])*[224,313,368][names.index(w)]
    v=p[j]
    a=u+np.array([.6,-.8])*(v[0]-u[0])*.5
    b=v-np.array([.425*(v[0]-u[0]),0])
    t=np.linspace(0,1,29,endpoint=False)[:,None]
    arc=(1-t)**3*u+3*t*(1-t)**2*a+3*t*t*(1-t)*b+t**3*v
    return np.vstack((p[:i+1],arc,p[j:]))
def refine(w,c):
    a,gs=original(w,c)
    if c in cuts:gs[0]=terminal(gs[0],c,w)
    if c=='5':gs[0]=build5(w,gs[0])
    if c=='Q':gs=buildQ(w)
    return a,gs
if __name__=='__main__':
    for w in names:
        print(w)
        for c in fonts[w]:
            a,p=refine(w,c)
            result=unpack(path(p))
            if len(result)!=len(p):print('changed topology',c,len(p),len(result))
            if c=='Q':
                for g in p:print(g[corners(g)])
