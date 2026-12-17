"""Closed, absolute SVG paths on the 112-unit artboard. No raw XML or registry edits."""
from functools import lru_cache
import math
import re
from audit import TOKEN, COUNT

FIELDS={'front_path','back_path','anchor','safe_box','rear_role'}

def _bezier(points):
    """Include endpoints and all interior extrema for quadratic and cubic curves."""
    yield points[-1]
    for axis in zip(*points):
        if len(axis)==3:
            x,y,z=axis
            a,b,c=0,x-2*y+z,y-x
        else:
            x,y,z,w=axis
            a,b,c=w-3*z+3*y-x,2*(z-2*y+x),y-x
        if abs(a)<1e-10:
            roots=[-c/b] if abs(b)>1e-10 else []
        else:
            d=b*b-4*a*c
            roots=[(-b+t*math.sqrt(d))/(2*a) for t in (-1,1)] if d>=0 else []
        for t in roots:
            if 0<t<1:
                row=points
                while len(row)>1:
                    row=[tuple(x+(y-x)*t for x,y in zip(u,v)) for u,v in zip(row,row[1:])]
                yield row[0]

def _arc(start,args):
    # SVG endpoint-to-centre conversion. Only keep extrema on the swept interval.
    rx,ry,angle,large,sweep,x,y=args
    if min(rx,ry)<.01 or large not in (0,1) or sweep not in (0,1):
        raise ValueError('圆弧半径须为正，两个标志须为 0 或 1')
    yield x,y
    if start==(x,y):return
    phi=math.radians(angle)
    c,s=math.cos(phi),math.sin(phi)
    dx,dy=(start[0]-x)/2,(start[1]-y)/2
    u,v=(c*dx+s*dy)/rx,(-s*dx+c*dy)/ry
    k=max(1,math.hypot(u,v))
    rx,ry,u,v=rx*k,ry*k,u/k,v/k
    radius=math.hypot(u,v)
    if radius<1e-10:raise ValueError('圆弧两个端点过近')
    h=math.sqrt(max(0,1-radius**2))/radius*(1 if large!=sweep else -1)
    a,b=h*v,-h*u
    cx=(start[0]+x)/2+c*rx*a-s*ry*b
    cy=(start[1]+y)/2+s*rx*a+c*ry*b
    first,last=math.atan2(v-b,u-a),math.atan2(-v-b,-u-a)
    sign=1 if sweep else -1
    length=(sign*(last-first))%math.tau
    for t in (math.atan2(-s*ry,c*rx),math.atan2(c*ry,s*rx)):
        for theta in (t,t+math.pi):
            if (sign*(theta-first))%math.tau<=length:
                yield (cx+c*rx*math.cos(theta)-s*ry*math.sin(theta),
                       cy+s*rx*math.cos(theta)+c*ry*math.sin(theta))

@lru_cache(maxsize=128)
def bounds(path):
    if not path or len(path)>8192 or TOKEN.sub('',path).strip(' ,\t\r\n'):
        raise ValueError('请提供绝对路径 M L H V Q C A Z，不能传 XML、相对命令或文件名')
    if re.search(r',\s*(?:,|[A-Z]|$)|(?:^|[A-Z])\s*,',path):
        raise ValueError('路径分隔符有误')
    tokens=TOKEN.findall(path)
    pts=[]
    cmd=origin=None
    i=0
    while i<len(tokens):
        if tokens[i] in COUNT:
            cmd=tokens[i]
            i+=1
        if cmd is None or (origin is None)!=(cmd=='M'):
            raise ValueError('每段外轮廓必须以 M 开始并以 Z 闭合')
        count=COUNT[cmd]
        raw=tokens[i:i+count]
        if len(raw)!=count or any(v in COUNT for v in raw):
            raise ValueError(f'{cmd} 的坐标不完整')
        if cmd=='A' and any(v not in ('0','1') for v in raw[3:5]):
            raise ValueError('圆弧标志必须是 0 或 1')
        args=list(map(float,raw))
        if not all(abs(x)<=1024 for x in args):
            raise ValueError('路径数值越界')
        i+=count
        if cmd=='M':
            origin=current=tuple(args)
            pts.append(current)
            cmd='L'
        elif cmd=='Z':
            origin=cmd=None
        else:
            if cmd=='H':end=(args[0],current[1])
            elif cmd=='V':end=(current[0],args[0])
            else:end=tuple(args[-2:])
            if cmd in ('C','Q'):
                pts.extend(_bezier([current]+list(zip(args[::2],args[1::2]))))
            elif cmd=='A':pts.extend(_arc(current,args))
            else:pts.append(end)
            current=end
    if not pts or origin is not None:raise ValueError('轮廓为空或缺少 Z')
    xs,ys=zip(*pts)
    x,y,r,b=[round(v,7) for v in (min(xs),min(ys),max(xs),max(ys))]
    if min(x,y)<0 or max(r,b)>112 or min(r-x,b-y)<1:
        raise ValueError('外轮廓必须在 0–112 内且具有有效面积')
    return x,y,r-x,b-y

def geometry(p):
    if p.get('style','flat')!='flat' or 'layout' in p or 'wordmark' in p:
        raise ValueError('custom 仅支持 flat，不套用预设 layout 或电脑字标')
    front=p.get('front_path')
    if not isinstance(front,str) or not front.strip():
        raise ValueError('shape 为 custom 时必须提供 front_path')
    back=p.get('back_path',front)
    part='back_path' in p
    role=p.get('rear_role','part' if part else 'stack')
    if role not in ('part','stack') or (role=='part' and not part):
        raise ValueError('rear_role 只能用 part（提供 back_path）或 stack（叠层）')
    if front==back and not (any(p.get('offset',[0,0])) or p.get('back_scale',100)!=100 or p.get('back_angle',0)):
        raise ValueError('相同前后板会完全重合。请指定 offset 或另画 back_path')
    def layer(key,d):
        if not isinstance(d,str):raise ValueError(f'{key} 必须是闭合路径字符串')
        try:box=bounds(d)
        except ValueError as e:raise ValueError(f'{key} 无效，{e}') from e
        return f'<path fill-rule="evenodd" clip-rule="evenodd" d="{d}"/>',box
    geo,box=layer('front_path',front)
    rear,bbox=layer('back_path',back)
    x,y,w,h=box
    def pair(key,default):
        a=p.get(key,default)
        if not isinstance(a,(tuple,list)) or len(a)!=2 or not all(type(v) in (int,float) and 0<=v<=112 for v in a):
            raise ValueError(f'{key} 需要两个 0–112 的数值')
        return a
    center=pair('anchor',[x+w/2,y+h/2])
    safe=pair('safe_box',[.7*w,.7*h])
    if not (x<center[0]<x+w and y<center[1]<y+h):
        raise ValueError('anchor 必须在前板范围内')
    if min(w,h)<16 or min(safe)<10 or safe[0]>w or safe[1]>h:
        raise ValueError('前板过小或 safe_box 超出范围，请按 112 网格绘制')
    return dict(front=geo,back=rear,bbox=box,rear_box=bbox,center=center,safe_box=safe,
                role='独立部件' if role=='part' else '错位叠放')
