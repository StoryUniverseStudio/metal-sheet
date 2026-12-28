"""Builds the parametric Metal sheet node group: flat stock with an outline, holes, tabs and a worked surface. Imported by the other scripts."""
import bpy,math
def build():
    g=bpy.data.node_groups.new('Metal sheet','GeometryNodeTree'); g.is_modifier=True; I=g.interface
    I.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry'); I.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    def S(p,n,t,d=None,lo=None,hi=None,sub=None,tip=''):
        s=I.new_socket(n,in_out='INPUT',socket_type='NodeSocket'+t,parent=p); s.description=tip
        if sub: s.subtype=sub
        if d is not None: s.default_value=d
        if lo is not None: s.min_value=lo
        if hi is not None: s.max_value=hi
        return s
    p=I.new_panel('Size'); S(p,'Length','Float',.3,.002,20,'DISTANCE'); S(p,'Width','Float',.2,.004,5,'DISTANCE'); S(p,'Thickness','Float',.002,.0003,.05,'DISTANCE'); S(p,'Edge radius','Float',.0005,.0001,.01,'DISTANCE','How rounded the edges are')
    p=I.new_panel('Outline'); menus=[S(p,f'End {k}','Menu') for k in '12']; S(p,'Tip length','Float',.045,.002,1,'DISTANCE','For pointed and leaf ends'); S(p,'Taper','Float',0.,0,.9,'FACTOR','How much narrower it gets towards End 2')
    p=I.new_panel('Holes'); S(p,'Holes','Int',0,0,200,tip='Along the sheet'); S(p,'Hole rows','Int',1,1,100,tip='Side by side, across the sheet'); S(p,'Hole size','Float',.005,.001,.2,'DISTANCE','Diameter'); S(p,'Hole margin','Float',.012,.002,1,'DISTANCE','From an end or a fold to the first hole')
    p=I.new_panel('Tabs'); S(p,'Tabs','Int',0,0,50,tip='Cuts End 1 into this many strips and leaves out every second one. 0 for none'); S(p,'Tab length','Float',.02,.001,1,'DISTANCE'); S(p,'Other half','Bool',False,tip='Keeps the strips that the first half leaves out, so two sheets fit together')
    p=I.new_panel('Folds'); [(S(p,f'Flap {k}','Float',0.,0,5,'DISTANCE',f'How much of End {k} is past the fold'),S(p,f'Fold {k}','Float',0.,0,5,'DISTANCE','Length used up by the bend itself')) for k in '12']; S(p,'Holes per flap','Int',0,0,200)
    p=I.new_panel('Condition'); S(p,'Seed','Int',1,0,100000,tip='A different strap for each number')
    for n,d,tip in(('Unevenness',.5,'Slightly wavy edges and thickness, from being forged by hand'),('Hammer marks',.5,'Shallow, overlapping dents'),('Edge wear',.4,'Rubbed, softened edges'),('Pitting',.3,'Small rust pits. Hero only')): S(p,n,'Float',d,0,1,'FACTOR',tip)
    p=I.new_panel('Materials'); S(p,'Metal','Material')
    menu=S(None,'Detail','Menu',tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    # used by models that bend a sheet, and hidden from people
    for n,tip in(('Roll length','How much of End 1 will be curled, so its inside is left smooth'),('Shift','Moves the middle, when the two sides differ')): S(None,n,'Float',0.,-20,20,'DISTANCE',tip).hide_in_modifier=True
    p=I.new_panel('Keyhole'); S(p,'Keyhole','Bool',False,tip='Cuts a keyhole, with its slot pointing towards End 1. Not shown at Background'); S(p,'Keyhole position','Float',0.,-10,10,'DISTANCE','From the middle of the sheet to the middle of the round part, towards End 2'); S(p,'Keyhole width','Float',.011,.002,.2,'DISTANCE','Of the round part'); S(p,'Keyhole height','Float',.026,.003,.5,'DISTANCE','Top to bottom'); S(p,'Slot width','Float',.005,.001,.1,'DISTANCE')
    p=I.new_panel('Opening'); S(p,'Opening','Bool',False,tip='Cuts a slot along the sheet, for a hasp or a latch. Not shown at Background'); S(p,'Opening position','Float',0.,-10,10,'DISTANCE','From the middle of the sheet to the middle of the slot, towards End 2'); S(p,'Opening length','Float',.0245,.003,5,'DISTANCE'); S(p,'Opening width','Float',.0065,.002,1,'DISTANCE')
    X=0
    def N(t,**k):
        nonlocal X
        n=g.nodes.new(t); X+=1; n.location=((X%40)*190,-(X//40)*320)
        for a,b in k.items(): setattr(n,a,b)
        return n
    L=g.links.new; gi=N('NodeGroupInput').outputs
    def put(v,s):
        if isinstance(v,(int,float,tuple)): s.default_value=v
        else: L(v,s)
    def m(op,*a):
        n=N('ShaderNodeMath',operation=op)
        for i,v in enumerate(a): put(v,n.inputs[i])
        return n.outputs[0]
    add=lambda *a:a[0] if len(a)==1 else m('ADD',a[0],add(*a[1:]))
    mul=lambda *a:a[0] if len(a)==1 else m('MULTIPLY',a[0],mul(*a[1:]))
    sub=lambda a,b:m('SUBTRACT',a,b); div=lambda a,b:m('DIVIDE',a,b); ab=lambda a:m('ABSOLUTE',a); mn=lambda a,b:m('MINIMUM',a,b); mx=lambda a,b:m('MAXIMUM',a,b); gt=lambda a,b:m('GREATER_THAN',a,b)
    gauss=lambda t:m('EXPONENT',mul(t,t,-1.)); cl=lambda v,a,b:mn(mx(v,a),b); sw=lambda f,a,b:add(mul(sub(1.,f),a),mul(f,b))
    def xyz(a,b,c):
        n=N('ShaderNodeCombineXYZ'); [put(v,n.inputs[i]) for i,v in enumerate((a,b,c))]; return n.outputs[0]
    def sep(v): n=N('ShaderNodeSeparateXYZ'); L(v,n.inputs[0]); return n.outputs[:3]
    def vadd(a,b): n=N('ShaderNodeVectorMath',operation='ADD'); put(a,n.inputs[0]); put(b,n.inputs[1]); return n.outputs[0]
    def rnd(i,a=0.,b=1.):
        c=N('FunctionNodeInputInt'); c.integer=i; n=N('FunctionNodeRandomValue',data_type='FLOAT'); f=[s for s in n.inputs if s.type=='VALUE']; f[0].default_value=a; f[1].default_value=b; L(c.outputs[0],n.inputs['ID']); L(gi['Seed'],n.inputs['Seed']); return [o for o in n.outputs if o.type=='VALUE'][0]
    def choose(sock,names):
        n=N('GeometryNodeMenuSwitch',data_type='INT'); n.enum_items.clear()
        for i,q in enumerate(names): n.enum_items.new(q); n.inputs[q].default_value=i
        L(gi[sock],n.inputs[0]); return n.outputs[0]
    def pick(idx,*v):
        n=N('GeometryNodeIndexSwitch',data_type='FLOAT'); [n.index_switch_items.new() for _ in v[2:]]; L(idx,n.inputs[0]); [put(q,n.inputs[i+1]) for i,q in enumerate(v)]; return n.outputs[0]
    lvl=choose('Detail',('Hero','Standard','Background')); menu.default_value='Hero'; tips=[choose('End 1',('Square','Rounded','Pointed','Leaf','Oval','Shield')),choose('End 2',('Square','Rounded','Pointed','Leaf','Oval','Shield'))]; ro=gt(gi['Tabs'],.5); tips[0]=mul(tips[0],sub(1.,ro)); less=lambda a,b:m('LESS_THAN',a,b); eq=lambda a,b:m('COMPARE',a,b,.1)
    for q in menus: q.default_value='Square'
    hero=pick(lvl,1.,0.,0.); mid=pick(lvl,1.,1.,0.); back=sub(1.,mid)
    W,T=gi['Width'],gi['Thickness']; r=mn(gi['Edge radius'],mn(mul(T,.45),mul(W,.2)))
    # s runs along the sheet from the middle section's centre. d0 is where a side's fold starts, be where it ends, and U the end of the sheet
    used=add(gi['Flap 1'],gi['Fold 1'],gi['Flap 2'],gi['Fold 2']); mid2=mul(sub(gi['Length'],used),.5); sd=[]
    for k in '12':
        d0=add(mid2,mul(gi['Shift'],1. if k=='1' else -1.)); free=gi[f'Flap {k}']; be=add(d0,gi[f'Fold {k}']); U=add(be,free); tl=mn(add(gi['Tip length'],mul(eq(tips[int(k)-1],4.),99.)),mul(sw(gt(add(free,gi[f'Fold {k}']),1e-7),d0,free),.9)); sd.append(dict(d0=d0,be=be,free=free,U=U,tl=tl))
    a,b=sd; Lt=add(a['U'],b['U'])
    # tabs: v is 0 where the roll starts, or part-way down a plain tab. The notches between tabs reach v = cut
    Kn=mx(gi['Tabs'],1.); cw_=div(W,Kn); room=mn(.0005,mul(cw_,.06)); rolled=mul(ro,gt(gi['Roll length'],1e-6)); roll=sw(rolled,mul(gi['Tab length'],.7),gi['Roll length']); cut=mx(sub(gi['Tab length'],roll),1e-5); half=sub(a['U'],roll); start=gi['Other half']; end=add(half,b['U'])
    ke=pick(lvl,3.,1.,0.); fine=mul(mx(gi['Keyhole'],gi['Opening']),mid); nrow=mx(m('ROUND',div(Lt,pick(lvl,.0009,sw(fine,.0032,.0018),1.))),1.); ncol=mx(m('ROUND',div(W,pick(lvl,.0009,sw(fine,.0040,.0018),10.))),1.)
    nr=pick(lvl,add(nrow,6.),add(nrow,2.),13.); nc=pick(lvl,add(ncol,6.),add(ncol,2.),1.)
    kr=pick(lvl,3.,1.,1.); body_=sub(end,cut); step=pick(lvl,.0009,.0032,1.)
    secs=[(kr,mul(roll,-1.),sub(r,roll)),(mx(m('ROUND',div(roll,step)),pick(lvl,24.,8.,1.)),sub(r,roll),0.),(pick(lvl,4.,1.,1.),0.,cut),(kr,cut,add(cut,r)),(mx(m('ROUND',div(body_,step)),2.),add(cut,r),sub(end,r)),(kr,sub(end,r),end)]
    mc=mx(m('ROUND',div(cw_,pick(lvl,.0009,.0040,10.))),1.); kc=pick(lvl,3.,1.,0.); cell=add(mc,mul(kc,2.))
    nr=sw(ro,nr,pick(lvl,add(*[q[0] for q in secs]),add(*[q[0] for q in secs]),13.)); nc=sw(ro,nc,mul(cell,Kn))
    gr=N('GeometryNodeMeshGrid'); gr.inputs[0].default_value=1.; gr.inputs[1].default_value=1.; L(add(nr,1.),gr.inputs[2]); L(add(nc,1.),gr.inputs[3])
    px,py,_=sep(N('GeometryNodeInputPosition').outputs[0]); i=m('ROUND',mul(add(px,.5),nr)); j=m('ROUND',mul(add(py,.5),nc)); ke1=mx(ke,1.)
    ring=lambda i,n,size,rr:add(mul(div(mn(i,ke),ke1),rr),mul(div(cl(sub(i,ke),0.,n),n),sub(size,mul(rr,2.))),mul(div(mx(sub(sub(i,ke),n),0.),ke1),rr))
    keys=[mul(a['U'],-1.),*(sub(mul(a['tl'],f),a['U']) for f in(.38,.79,1.))]
    keys+=[mul(mn(q,sub(a['U'],a['tl'])),-1.) for q in(a['be'],mul(add(a['be'],a['d0']),.5),a['d0'])]+[mn(q,sub(b['U'],b['tl'])) for q in(b['d0'],mul(add(b['be'],b['d0']),.5),b['be'])]+[sub(b['U'],mul(b['tl'],f)) for f in(1.,.79,.38)]+[b['U']]
    for q,v in enumerate((*(mul(roll,-z) for z in(1.,.8,.6,.4,.2)),0.,cut)): keys[q]=sw(ro,keys[q],sub(v,half))
    v=mul(roll,-1.); q=i
    for n,z0,z1 in secs: v=add(v,mul(cl(div(q,n),0.,1.),sub(z1,z0))); q=sub(q,n)
    s=sw(back,sw(ro,sub(ring(i,nrow,Lt,r),a['U']),sub(v,half)),pick(i,*keys)); v=add(s,half); past=sw(ro,1.,cl(div(sub(v,cut),.02),0.,1.))
    s0=sw(ro,mul(a['U'],-1.),sub(cut,half)); wide=lambda s:mul(W,sub(1.,mul(gi['Taper'],cl(div(sub(s,s0),sub(b['U'],s0)),0.,1.)))); Wl=wide(s)
    right=gt(s,0.); P=lambda k:sw(right,a[k],b[k]); u=ab(s); U=P('U'); de=sub(U,u); tl=P('tl')
    s3=[rnd(q,0.,60.) for q in(1,2,3)]
    def noise(sx,sy,det,o=0.,src=None):
        n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1.; n.inputs['Detail'].default_value=det; q=src or(s,0.,0.); L(xyz(add(mul(q[0],sx),s3[0],o),add(mul(q[1],sy),s3[1]) if q[1]!=0. else s3[1],add(mul(q[2],7.),s3[2]) if q[2]!=0. else s3[2]),n.inputs['Vector']); return mul(sub(n.outputs[0],.5),2.4)
    # outline
    t=div(de,tl); qd=cl(div(de,mul(Wl,.5)),0.,1.); tip=sw(right,tips[0],tips[1]); H=math.pi/2
    leaf=mul(m('POWER',mx(m('SINE',mul(mn(div(t,.5),1.),H)),0.),.9),sub(1.,mul(gauss(div(sub(t,.79),.12)),.45)))
    f=mx(pick(tip,1.,m('SQRT',mx(sub(1.,mul(sub(1.,qd),sub(1.,qd))),0.)),m('POWER',cl(t,0.,1.),.8),leaf,m('SQRT',mx(sub(1.,mul(sub(1.,cl(div(de,U),0.,1.)),sub(1.,cl(div(de,U),0.,1.)))),0.)),sub(1.,mul(sub(1.,cl(t,0.,1.)),sub(1.,cl(t,0.,1.))))),.06)
    hw=mul(Wl,.5,f,add(1.,mul(noise(28,0,1,5.),gi['Unevenness'],.05,mid,past))); rl=mn(r,mul(hw,.6))
    y=sw(back,sub(ring(j,ncol,mul(hw,2.),rl),hw),mul(py,2.,hw)); ci=mn(m('FLOOR',div(add(j,.001),cell)),sub(Kn,1.)); jj=sub(j,mul(ci,cell)); k1=mx(kc,1.); rc=mn(r,mul(cw_,.2))
    lay=add(mul(div(mn(jj,kc),k1),rc),mul(div(cl(sub(jj,kc),0.,mc),mc),sub(cw_,mul(rc,2.))),mul(div(mx(sub(sub(jj,kc),mc),0.),k1),rc)); y=sw(ro,y,mul(div(sub(add(mul(ci,cw_),lay),mul(W,.5)),mul(W,.5)),hw))
    # nail holes: evenly spaced in the middle and in each arm
    arm=gt(u,mul(add(P('d0'),P('be')),.5)); mg=gi['Hole margin']; n=m('ROUND',sw(arm,gi['Holes'],gi['Holes per flap']))
    lo=sw(arm,mul(mn(sub(a['d0'],mg),mul(a['d0'],.9)),-1.),mn(add(P('be'),mg),sub(U,mul(P('free'),.5)))); hi=sw(arm,mn(sub(b['d0'],mg),mul(b['d0'],.9)),mx(sub(U,mg),sub(U,mul(P('free'),.5))))
    lo=sw(mul(ro,sub(1.,arm)),lo,mn(add(sub(cut,half),mx(mul(gi['Hole size'],2.),.006)),hi))
    one=gt(1.5,n); ce=mul(add(lo,hi),.5); lo,hi=sw(one,lo,ce),sw(one,hi,ce); gap=mx(div(sub(hi,lo),mx(sub(n,1.),1.)),1e-6); v=sw(arm,s,u)
    c=add(lo,mul(cl(m('ROUND',div(sub(v,lo),gap)),0.,mx(sub(n,1.),0.)),gap)); dv=sub(v,c); rows=gi['Hole rows']; hh=mul(mx(sub(mul(wide(sw(arm,c,mul(c,sw(right,-1.,1.)))),.5),mul(gi['Hole size'],1.8)),0.),gt(rows,1.5)); g2=mx(div(mul(hh,2.),mx(sub(rows,1.),1.)),1e-6); dy=sub(y,sub(mul(cl(m('ROUND',div(add(y,hh),g2)),0.,sub(rows,1.)),g2,gt(rows,1.5)),hh)); hd=m('SQRT',add(mul(dv,dv),mul(dy,dy),1e-12)); hr=mul(gi['Hole size'],.5); on=mul(gt(n,.5),mid); hd=add(hd,mul(sub(1.,on),9.))
    # a keyhole is a circle and a rounded slot. kd is the distance to its edge and kx, ky the way out, written as if it were a round hole
    kR=mul(gi['Keyhole width'],.5); kw=mn(mul(gi['Slot width'],.5),mul(kR,.95)); kq=mul(kw,.35); kh=mul(sub(gi['Keyhole height'],kR),.5); ex_=sub(s,add(gi['Keyhole position'],mul(sub(b['U'],a['U']),.5))); sx_=add(ex_,kh)
    kc_=m('SQRT',add(mul(ex_,ex_),mul(y,y),1e-12)); qa=sub(ab(sx_),sub(kh,kq)); qb=sub(ab(y),sub(kw,kq)); oa,ob=mx(qa,0.),mx(qb,0.); ol=m('SQRT',add(mul(oa,oa),mul(ob,ob),1e-14)); out_=gt(ol,1e-6); side=gt(qa,qb)
    kb=sub(add(mul(out_,ol),mn(mx(qa,qb),0.)),kq); gx=mul(sw(out_,side,div(oa,ol)),m('SIGN',sx_)); gy=mul(sw(out_,sub(1.,side),div(ob,ol)),m('SIGN',y)); circ=less(sub(kc_,kR),kb)
    kd=sw(circ,kb,sub(kc_,kR)); kx=sw(circ,gx,div(ex_,kc_)); ky=sw(circ,gy,div(y,kc_)); kv=mx(add(hr,kd),1e-5); key=mul(gi['Keyhole'],mid,less(kv,hd)); hd=sw(key,hd,kv); dv=sw(key,dv,mul(kx,kv)); dy=sw(key,dy,mul(ky,kv))
    # the opening is a rounded slot, handled the same way
    oq=mul(gi['Opening width'],.18); os_=sub(s,add(gi['Opening position'],mul(sub(b['U'],a['U']),.5))); qa=sub(ab(os_),sub(mul(gi['Opening length'],.5),oq)); qb=sub(ab(y),sub(mul(gi['Opening width'],.5),oq)); oa,ob=mx(qa,0.),mx(qb,0.); ol=m('SQRT',add(mul(oa,oa),mul(ob,ob),1e-14)); out_=gt(ol,1e-6); side=gt(qa,qb)
    ko=mx(add(hr,sub(add(mul(out_,ol),mn(mx(qa,qb),0.)),oq)),1e-5); slot=mul(gi['Opening'],mid,less(ko,hd)); hd=sw(slot,hd,ko); dv=sw(slot,dv,mul(sw(out_,side,div(oa,ol)),m('SIGN',os_),ko)); dy=sw(slot,dy,mul(sw(out_,sub(1.,side),div(ob,ol)),m('SIGN',y),ko)); key=mx(key,slot)
    set0=N('GeometryNodeSetPosition'); L(gr.outputs[0],set0.inputs['Geometry']); L(xyz(s,y,0.),set0.inputs['Position'])
    cap=N('GeometryNodeCaptureAttribute',domain='POINT'); names=('s','y','hw','rl','hd','dv','dy','j','key'); [cap.capture_items.new('FLOAT',q) for q in names]; L(gr.outputs[0],cap.inputs[0]); [L(q,cap.inputs[k]) for k,q in zip(names,(s,y,hw,rl,hd,dv,dy,j,key))]; L(cap.outputs[0],set0.inputs['Geometry']); C=cap.outputs
    fc=N('GeometryNodeCaptureAttribute',domain='FACE'); [fc.capture_items.new('FLOAT',q) for q in('cell','v')]; L(set0.outputs[0],fc.inputs[0]); L(m('FLOOR',div(C['j'],cell)),fc.inputs['cell']); L(add(C['s'],half),fc.inputs['v']); mine=lambda q:eq(m('MODULO',q,2.),start)
    # a small hole can fall inside one large face, so always cut the face it lands on, or the four nearest at Standard for a rounder hole
    reach=pick(lvl,.501,.999,0.)
    long=sw(ro,div(sub(Lt,mul(r,2.)),nrow),div(sub(body_,mul(r,2.)),mx(m('ROUND',div(body_,step)),2.))); wide_=sw(ro,div(mul(sub(C['hw'],C['rl']),2.),ncol),mul(div(sub(cw_,mul(rc,2.)),mc),div(C['hw'],mul(W,.5)))); inside=mul(less(C['key'],.5),less(C['hd'],mul(m('SQRT',add(mul(long,long),mul(wide_,wide_))),pick(lvl,1.,1.6,0.))),less(ab(C['dv']),mul(long,reach)),less(ab(C['dy']),mul(wide_,reach)))
    dl=N('GeometryNodeDeleteGeometry',domain='FACE'); L(fc.outputs[0],dl.inputs[0]); L(gt(add(less(C['hd'],hr),inside,mul(ro,less(fc.outputs['v'],cut),sub(1.,mine(fc.outputs['cell'])))),.5),dl.inputs[1])
    # a little room between knuckles
    own=mn(m('FLOOR',div(add(C['j'],.001),cell)),sub(Kn,1.)); base=mine(own); own=sub(own,mul(less(sub(C['j'],mul(own,cell)),.5),sub(1.,base))); midc=mul(sub(add(own,.5),mul(Kn,.5)),cw_); rel=div(sub(C['y'],midc),mul(cw_,.5)); vC=add(C['s'],half)
    ins=N('GeometryNodeSetPosition'); L(dl.outputs[0],ins.inputs['Geometry']); L(gt(mul(ro,less(vC,sub(cut,1e-6))),.5),ins.inputs['Selection']); L(xyz(0.,mul(room,-.5,rel,sw(gt(rel,0.),gt(own,.5),less(own,sub(Kn,1.5)))),0.),ins.inputs['Offset'])
    en=N('GeometryNodeInputMeshEdgeNeighbors').outputs[0]; ev=N('GeometryNodeFieldOnDomain',data_type='FLOAT',domain='EDGE'); L(m('LESS_THAN',en,1.5),ev.inputs[0]); rim=N('GeometryNodeCaptureAttribute',domain='POINT'); rim.capture_items.new('FLOAT','rim'); L(ins.outputs[0],rim.inputs[0]); L(ev.outputs[0],rim.inputs['rim'])
    near=mul(gt(rim.outputs['rim'],.01),gt(add(hr,pick(lvl,.006,.011,.006)),C['hd']),gt(sub(C['hw'],ab(C['y'])),1e-6),gt(sub(sw(gt(C['s'],0.),a['U'],b['U']),ab(C['s'])),1e-6),sw(ro,1.,gt(vC,add(cut,1e-5)))); k=div(hr,C['hd'])
    sn=N('GeometryNodeSetPosition'); L(rim.outputs[0],sn.inputs['Geometry']); L(gt(near,.5),sn.inputs['Selection']); qx,qy,_=sep(N('GeometryNodeInputPosition').outputs[0]); sg=sw(gt(qx,0.),-1.,1.); armc=gt(ab(C['s']),mul(add(sw(gt(C['s'],0.),a['d0'],b['d0']),sw(gt(C['s'],0.),a['be'],b['be'])),.5))
    L(xyz(mul(C['dv'],sub(k,1.),sw(armc,1.,sg)),mul(C['dy'],sub(k,1.)),0.),sn.inputs['Offset'])
    c2=N('GeometryNodeCaptureAttribute',domain='POINT'); [c2.capture_items.new('FLOAT',q) for q in('S','Y','D')]; L(sn.outputs[0],c2.inputs[0]); qx,qy,_=sep(N('GeometryNodeInputPosition').outputs[0]); L(qx,c2.inputs['S']); L(qy,c2.inputs['Y']); L(sw(gt(near,.5),C['hd'],hr),c2.inputs['D'])
    # give it thickness: walls appear round the outline and through every hole
    ex=N('GeometryNodeExtrudeMesh'); L(c2.outputs[0],ex.inputs['Mesh']); L(xyz(0.,0.,1.),ex.inputs['Offset']); ex.inputs['Offset Scale'].default_value=.01; [setattr(q,'default_value',False) for q in ex.inputs if q.name=='Individual']
    cs=N('GeometryNodeCaptureAttribute',domain='FACE'); cs.capture_items.new('FLOAT','wall'); L(ex.outputs[0],cs.inputs[0]); L(ex.outputs['Side'],cs.inputs['wall'])
    fl=N('GeometryNodeFlipFaces'); L(c2.outputs[0],fl.inputs[0]); jn=N('GeometryNodeJoinGeometry'); L(cs.outputs[0],jn.inputs[0]); L(fl.outputs[0],jn.inputs[0]); mg_=N('GeometryNodeMergeByDistance'); L(jn.outputs[0],mg_.inputs[0]); mg_.inputs['Distance'].default_value=4e-6
    s,y,D,wall=c2.outputs['S'],c2.outputs['Y'],c2.outputs['D'],cs.outputs['wall']; top=gt(sep(N('GeometryNodeInputPosition').outputs[0])[2],.005)
    right=gt(s,0.); u=ab(s); sgn=sw(right,-1.,1.); src=(s,y,top); un=gi['Unevenness']
    d=mn(mul(sub(C['hw'],ab(y)),.92),sub(P('U'),u)); v=add(s,half); flat=sw(rolled,1.,cl(div(v,cut),0.,1.)); dc=mx(sub(mul(sub(cw_,room),.5),ab(sub(C['y'],midc))),0.); d=sw(ro,d,sw(gt(vC,sub(cut,1e-6)),mn(dc,add(v,roll)),mn(d,add(sub(v,cut),mul(base,9.))))); d=mx(d,0.); dh=mx(sub(D,hr),0.); wn=add(.6,mul(noise(45,45,2,9.,src),.7)); we=mul(gi['Edge wear'],mx(wn,0.)); rr=mn(mul(C['rl'],add(1.,mul(we,.9))),mul(T,.48))
    def fillet(d,rr): e=mx(sub(rr,d),0.); return sub(rr,m('SQRT',mx(sub(mul(rr,rr),mul(e,e)),0.)))
    drop=mul(add(fillet(d,rr),fillet(dh,mul(rr,.7)),mul(gauss(div(dh,.0022)),.00022,gt(5.,D))),mid)
    def vor(cell,off,smooth):
        n=N('ShaderNodeTexVoronoi',voronoi_dimensions='2D',feature='SMOOTH_F1' if smooth else 'F1'); n.inputs['Scale'].default_value=1.; n.inputs['Randomness'].default_value=.9
        if smooth: n.inputs['Smoothness'].default_value=.18
        w1=noise(60,60,1,off+3.,src); L(xyz(add(div(s,cell),s3[0],mul(w1,.35)),add(div(y,cell),s3[1],mul(top,9.),off),0.),n.inputs['Vector']); return n
    hv=vor(.0125,1.,True).outputs['Distance']; ham=mul(sub(mul(hv,hv),.40),.0023,gi['Hammer marks'],add(.65,mul(noise(18,18,1,14.,src),.6)),mid)
    pn=N('ShaderNodeTexNoise'); pn.inputs['Scale'].default_value=1.; pn.inputs['Detail'].default_value=2.; L(xyz(add(mul(s,520.),s3[1]),add(mul(y,520.),s3[2]),mul(top,5.)),pn.inputs['Vector']); area=cl(add(.35,noise(22,22,2,31.,src)),0.,1.); pit=mul(cl(mul(sub(pn.outputs[0],sub(.66,mul(area,.12))),9.),0.,1.),gi['Pitting'],hero,gt(d,mul(rr,1.6)))
    wav=mul(add(mul(noise(14,14,2,40.,src),.09),mul(noise(130,130,2,44.,src),.018)),T,un,mid)
    curl=mul(rolled,sub(1.,flat)); h=sw(top,add(drop,mul(sub(0.,ham),.35,flat),mul(curl,sub(mul(pit,.00026),add(wav,mul(ham,.6))))),add(T,mul(add(wav,ham),flat),mul(drop,-1.),mul(pit,-.00028,flat))); h=sw(top,mx(h,mul(curl,-.0004)),mx(h,mul(T,.4)))
    ywob=mul(noise(7,0,1,50.,(s,0.,0.)),un,.0016,mn(div(W,.03),2.),mid,sw(ro,1.,cl(div(sub(v,cut),.02),0.,1.)))
    cw=N('GeometryNodeCaptureAttribute',domain='POINT'); ns=('wear','cav','U','V','top'); [cw.capture_items.new('FLOAT',q) for q in ns]; L(mg_.outputs[0],cw.inputs[0])
    ew=mul(cl(add(gauss(div(d,add(rr,.0004))),mul(gauss(div(dh,.0009)),.6)),0.,1.),we,1.5,mid); ho=mul(h,wall)
    for q,k in zip((ew,pit,s,y,h),ns): L(q,cw.inputs[k])
    fin=N('GeometryNodeSetPosition'); L(cw.outputs[0],fin.inputs['Geometry']); L(xyz(sub(s,mul(sub(b['U'],a['U']),.5)),add(y,ywob),h),fin.inputs['Position']); geo=fin.outputs[0]
    def store(n,val,dt,dom):
        nonlocal geo
        q=N('GeometryNodeStoreNamedAttribute',data_type=dt,domain=dom); q.inputs['Name'].default_value=n; L(geo,q.inputs['Geometry']); L(val,q.inputs['Value']); geo=q.outputs[0]
    o=cw.outputs
    store('UVMap',xyz(add(o['U'],mul(o['top'],wall),rnd(21,0.,3.)),add(o['V'],mul(o['top'],wall),rnd(22,0.,3.)),0.),'FLOAT2','CORNER'); store('wear',cl(o['wear'],0.,1.),'FLOAT','POINT'); store('cavity',cl(o['cav'],0.,1.),'FLOAT','POINT')
    n=N('GeometryNodeSetMaterial'); L(geo,n.inputs['Geometry']); L(gi['Metal'],n.inputs['Material']); geo=n.outputs[0]
    n=N('GeometryNodeSetShadeSmooth'); L(geo,n.inputs[0]); L(gt(mid,.5),n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); L(n.outputs[0],N('NodeGroupOutput').inputs[0]); return g
def new(name,g,col,**k):
    o=bpy.data.objects.new(name,bpy.data.meshes.new(name)); col.objects.link(o); md=o.modifiers.new('Metal sheet','NODES'); md.node_group=g; setin(md,**k); return o
def setin(md,**k):
    ids={s.name:s.identifier for s in md.node_group.interface.items_tree if s.item_type=='SOCKET' and s.in_out=='INPUT'}
    for n,v in k.items(): getattr(md.properties.inputs,ids[n.replace('_',' ')]).value=v
