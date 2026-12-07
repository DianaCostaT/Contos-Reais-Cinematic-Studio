"""Headless OpenGL 3.3 cinematic preview, Linux EGL; no window or Blender."""
import argparse, ctypes as C, math, os, pathlib, subprocess
import numpy as np
import trimesh
try: from .rig import walk_pose
except ImportError: from rig import walk_pose
os.environ.setdefault('EGL_PLATFORM','surfaceless')
os.environ.setdefault('LP_NUM_THREADS','4')
P,I,U,F=C.c_void_p,C.c_int,C.c_uint,C.c_float

def bind(lib,name,result,*args):
    f=getattr(lib,name); f.restype=result; f.argtypes=args; return f

def normalized(v):
    v=np.asarray(v,dtype='f4'); return v/max(np.linalg.norm(v),1e-8)

def translate(x,y,z):
    m=np.eye(4,dtype='f4');m[:3,3]=(x,y,z);return m

def scale(x,y,z): return np.diag([x,y,z,1]).astype('f4')
def rotation(a,axis): return trimesh.transformations.rotation_matrix(a,axis).astype('f4')

def camera(eye,target,aspect):
    f=normalized(np.array(target)-eye);s=normalized(np.cross(f,[0,1,0]));u=np.cross(s,f)
    v=np.eye(4,dtype='f4');v[:3,:3]=np.array([s,u,-f]);v[:3,3]=-v[:3,:3]@eye
    k=1/math.tan(math.radians(50)/2);n=.1;far=300
    p=np.array([[k/aspect,0,0,0],[0,k,0,0],[0,0,-(far+n)/(far-n),-2*far*n/(far-n)],[0,0,-1,0]],'f4')
    return p@v

class Renderer:
    def __init__(self,w,h):
        self.w,self.h=w,h; E=C.CDLL('libEGL.so.1'); self.G=C.CDLL('libGL.so.1')
        d=bind(E,'eglGetDisplay',P,P)(None);a=I();b=I()
        if not bind(E,'eglInitialize',U,P,C.POINTER(I),C.POINTER(I))(d,C.byref(a),C.byref(b)):raise RuntimeError('EGL initialization failed')
        if not bind(E,'eglBindAPI',U,U)(0x30A2):raise RuntimeError('OpenGL unavailable')
        config=P();n=I();attrs=(I*13)(0x3024,8,0x3023,8,0x3022,8,0x3025,24,0x3033,1,0x3040,8,0x3038)
        if not bind(E,'eglChooseConfig',U,P,C.POINTER(I),C.POINTER(P),I,C.POINTER(I))(d,attrs,C.byref(config),1,C.byref(n)) or not n.value:raise RuntimeError('No EGL config')
        surface=bind(E,'eglCreatePbufferSurface',P,P,P,C.POINTER(I))(d,config,(I*5)(0x3057,w,0x3056,h,0x3038))
        ctx=bind(E,'eglCreateContext',P,P,P,P,C.POINTER(I))(d,config,None,(I*5)(0x3098,3,0x30FB,3,0x3038))
        if not bind(E,'eglMakeCurrent',U,P,P,P,P)(d,surface,surface,ctx):raise RuntimeError('OpenGL context failed')
        print('Renderer:',self.gl('GetString',C.c_char_p,U)(0x1F01),flush=True)
        self.gl('Viewport',None,I,I,I,I)(0,0,w,h);self.gl('PixelStorei',None,U,I)(0x0D05,1)
        self.gl('Enable',None,U)(0x0B71)
        root=pathlib.Path(__file__).resolve().parents[1]/'shaders'
        self.program=self.link((root/'chat.vert').read_text(),(root/'chat.frag').read_text())
        self.gl('UseProgram',None,U)(self.program)
    def gl(self,name,result,*args):return bind(self.G,'gl'+name,result,*args)
    def compile(self,kind,source):
        s=self.gl('CreateShader',U,U)(kind);p=C.c_char_p(source.encode());self.gl('ShaderSource',None,U,I,C.POINTER(C.c_char_p),P)(s,1,C.byref(p),None);self.gl('CompileShader',None,U)(s);q=I();self.gl('GetShaderiv',None,U,U,C.POINTER(I))(s,0x8B81,C.byref(q))
        if not q.value:
            b=C.create_string_buffer(8192);self.gl('GetShaderInfoLog',None,U,I,P,P)(s,8192,None,b);raise RuntimeError(b.value.decode())
        return s
    def link(self,vs,fs):
        p=self.gl('CreateProgram',U)()
        for kind,s in ((0x8B31,vs),(0x8B30,fs)):self.gl('AttachShader',None,U,U)(p,self.compile(kind,s))
        self.gl('LinkProgram',None,U)(p);q=I();self.gl('GetProgramiv',None,U,U,C.POINTER(I))(p,0x8B82,C.byref(q))
        if not q.value:raise RuntimeError('Program link failed')
        return p
    def loc(self,n):return self.gl('GetUniformLocation',I,U,C.c_char_p)(self.program,n.encode())
    def f(self,n,x):self.gl('Uniform1f',None,I,F)(self.loc(n),float(x))
    def v(self,n,x):self.gl('Uniform3f',None,I,F,F,F)(self.loc(n),*map(float,x))
    def m(self,n,x):
        x=np.ascontiguousarray(x.T,dtype='f4');self.gl('UniformMatrix4fv',None,I,I,C.c_ubyte,P)(self.loc(n),1,0,x.ctypes.data)
    def upload(self,mesh,color=None):
        ids=mesh.faces.reshape(-1);v=mesh.vertices[ids];n=mesh.vertex_normals[ids]
        if color is None:
            try:color=mesh.visual.to_color().vertex_colors[ids,:3]/255 if mesh.visual.kind=='texture' else mesh.visual.vertex_colors[ids,:3]/255
            except (AttributeError,ValueError):color=(.65,.65,.65)
        c=np.broadcast_to(color,v.shape);a=np.ascontiguousarray(np.column_stack((v,n,c)),dtype='f4');vao=U();buf=U()
        self.gl('GenVertexArrays',None,I,C.POINTER(U))(1,C.byref(vao));self.gl('GenBuffers',None,I,C.POINTER(U))(1,C.byref(buf));self.gl('BindVertexArray',None,U)(vao);self.gl('BindBuffer',None,U,U)(0x8892,buf);self.gl('BufferData',None,U,C.c_size_t,P,U)(0x8892,a.nbytes,a.ctypes.data,0x88E4)
        for j in range(3):self.gl('VertexAttribPointer',None,U,I,U,C.c_ubyte,I,P)(j,3,0x1406,0,36,P(j*12));self.gl('EnableVertexAttribArray',None,U)(j)
        return vao.value,len(a)
    def draw(self,mesh,model,kind=0,metal=.1):
        self.m('model',model);self.f('kind',kind);self.f('metal',metal);self.gl('BindVertexArray',None,U)(mesh[0]);self.gl('DrawArrays',None,U,I,I)(4,0,mesh[1])
    def start(self,t,eye,target):
        self.f('time',t);self.v('eye',eye);self.m('vp',camera(eye,target,self.w/self.h));self.gl('ClearColor',None,F,F,F,F)(.09,.15,.23,1);self.gl('Clear',None,U)(0x4100)
    def pixels(self):
        a=np.empty((self.h,self.w,3),np.uint8);self.gl('ReadPixels',None,I,I,I,I,U,U,P)(0,0,self.w,self.h,0x1907,0x1401,a.ctypes.data);return np.ascontiguousarray(a[::-1])

def imported(renderer,path):
    scene=trimesh.load(path,force='scene',process=False);out=[]
    for node in scene.graph.nodes_geometry:
        transform,name=scene.graph[node];m=scene.geometry[name].copy();m.apply_transform(transform);out.append(renderer.upload(m))
    if not out:raise ValueError('No mesh found')
    return out

def grid(n=96,size=75):
    a=np.linspace(-size,size,n);x,z=np.meshgrid(a,a);v=np.column_stack((x.ravel(),np.zeros(n*n),z.ravel()));faces=[]
    for j in range(n-1):
        for i in range(n-1):
            q=j*n+i;faces.extend(((q,q+n,q+1),(q+1,q+n,q+n+1)))
    return trimesh.Trimesh(vertices=v,faces=faces,process=False)

def render(args):
    r=Renderer(args.width,args.height);sphere=trimesh.creation.icosphere(subdivisions=3);box=trimesh.creation.box();sea=r.upload(grid(),(.02,.08,.14));sky=r.upload(sphere,(1,1,1));silver=r.upload(sphere,(.55,.59,.63));dark=r.upload(box,(.11,.16,.19));white=r.upload(box,(.67,.68,.62));wood=r.upload(sphere,(.23,.12,.065));skin=r.upload(sphere,(.48,.29,.17));coat=r.upload(sphere,(.12,.19,.22));pants=r.upload(sphere,(.075,.09,.12));plane=imported(r,args.model) if args.model else [];hair=r.upload(sphere,(.042,.028,.018));eyeMesh=r.upload(sphere,(.025,.025,.025));rigMeshes={'skin':skin,'coat':coat,'pants':pants,'hair':hair,'eye':eyeMesh,'shoe':dark};green=r.upload(sphere,(.055,.14,.08));trunk=r.upload(box,(.13,.075,.035));earth=r.upload(grid(60,40),(.11,.15,.095));sand=r.upload(grid(60,40),(.30,.23,.14));stone=r.upload(box,(.18,.20,.24));rng=np.random.default_rng(59);forest=[(float(x),float(z),float(h)) for x,z,h in zip(rng.uniform(-18,18,42),rng.uniform(-13,40,42),rng.uniform(1.7,4.0,42)) if abs(x)>2.0];city=[(float(x),float(z),float(h)) for x in (-7,-11,7,11) for z,h in zip(range(-10,36,6),rng.uniform(3,10,8))]
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{args.width}x{args.height}','-r',str(args.fps),'-i','pipe:0','-an','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',args.output]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for i in range(round(args.seconds*args.fps)):
            t=i/args.fps;u=t/args.seconds;shot=min(2,int(u*3)) if args.scene=='demo' else {'aircraft':0,'ship':1,'human':2}[args.scene];q=u*3-shot if args.scene=='demo' else u
            if shot==0:
                x=1.2*math.sin(t*.6);y=3+.3*math.sin(t);z=t*2;target=np.array([x,y,z]);eye=target+np.array([10*math.cos(q*1.6),4.4,-12+q*3]);root=translate(x,y,z)@rotation(.2*math.sin(t),[0,0,1])@rotation(.2*math.cos(t),[0,1,0])
            elif shot==1:
                z=t*.7;target=np.array([0,1,z]);eye=target+np.array([7+q*2,5,-11+q*3]);root=translate(0,.35,z)@rotation(.12*math.sin(t*2),[0,0,1])
            else:
                z=t*.65;target=np.array([0,1.3,z]);eye=target+np.array([3-q*1.2,1.1,5.3]);root=translate(0,0,z)
            r.start(t,eye,target);r.draw(sky,translate(*eye)@scale(130,130,130),2)
            environment=args.environment if args.environment!='auto' else ('forest' if shot==2 else 'ocean')
            if environment=='ocean':r.draw(sea,translate(0,-.8,z),1)
            else:
                r.draw(sand if environment=='desert' else earth,translate(0,-.08,z),0,0)
                if environment=='forest':
                    for tx,tz,h in forest:
                        r.draw(trunk,translate(tx,h*.30,tz)@scale(.17,h*.60,.17));r.draw(green,translate(tx,h*.74,tz)@scale(.65,h*.46,.65))
                elif environment=='city':
                    for bx,bz,h in city:r.draw(stone,translate(bx,h/2,bz)@scale(3.2,h,3.8))
                elif environment=='mountain':
                    for j in range(8):r.draw(stone,translate((-1)**j*(7+j*2),0,j*7-14)@rotation(j*.4,[0,1,0])@scale(5,6+j*.4,5))
                elif environment=='desert':
                    for j in range(8):r.draw(wood,translate((-1)**j*(8+j),-.7,j*6-10)@scale(5,1.7,4))
            if shot==0:
                if plane:
                    for m in plane:r.draw(m,root,0,.7)
                else:
                    r.draw(silver,root@scale(.45,.45,2),0,.65);r.draw(white,root@translate(0,.3,.2)@scale(5,.12,1),0,.55);r.draw(white,root@translate(0,.1,-1.7)@scale(1.7,.1,.6));r.draw(white,root@translate(0,.5,-1.7)@scale(.14,1,.6))
                r.draw(dark,root@translate(0,0,2)@rotation(t*45,[0,0,1])@scale(.1,1.45,.07),0,.6)
            elif shot==1:
                r.draw(wood,root@scale(1.25,.48,2.9));r.draw(white,root@translate(0,.58,0)@scale(1.3,.28,2.5));r.draw(dark,root@translate(0,.95,-.5)@scale(.9,.65,.8));r.draw(wood,root@translate(0,2,0)@scale(.07,3,.07));r.draw(white,root@translate(.55,2,0)@rotation(.15*math.sin(t*2),[0,1,0])@scale(1.1,1.8,.06))
            else:
                for name,transform in walk_pose(t,root):r.draw(rigMeshes[name],transform,0,0)
            proc.stdin.write(r.pixels().tobytes())
    finally:proc.stdin.close();code=proc.wait()
    if code:raise RuntimeError('FFmpeg failed')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('output');p.add_argument('--model');p.add_argument('--scene',choices=['demo','aircraft','ship','human'],default='demo');p.add_argument('--environment',choices=['auto','ocean','forest','desert','city','mountain'],default='auto');p.add_argument('--width',type=int,default=360);p.add_argument('--height',type=int,default=640);p.add_argument('--fps',type=int,default=24);p.add_argument('--seconds',type=float,default=9);a=p.parse_args()
    if a.width%2 or a.height%2 or min(a.width,a.height,a.fps,a.seconds)<=0:raise ValueError('Invalid render settings')
    render(a)
