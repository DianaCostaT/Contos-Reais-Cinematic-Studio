"""Rigid-segment humanoid rig. Local transforms use Y-up, +Z forward."""
import math
import numpy as np
import trimesh

def T(x,y,z):
    m=np.eye(4,dtype='f4');m[:3,3]=(x,y,z);return m

def R(a,axis):return trimesh.transformations.rotation_matrix(a,axis).astype('f4')

def S(x,y,z):return np.diag([x,y,z,1]).astype('f4')

def walk_pose(t,root):
    phase=t*9.;p=math.sin(phase);q=math.cos(phase);root=root@T(0,.028*math.cos(2*phase),0)
    hips=root@T(0,1.02,0);spine=hips@R(.045*p,[0,0,1]);head=spine@T(0,.72,0)@R(.12*q,[0,1,0])
    out=[('pants',hips@S(.25,.18,.16)),('coat',spine@T(0,.27,0)@S(.29,.41,.19)),('skin',spine@T(0,.61,0)@S(.08,.11,.08)),('skin',head@S(.155,.205,.15)),('hair',head@T(0,.095,-.025)@S(.16,.135,.145)),('skin',head@T(0,-.015,.145)@S(.04,.052,.045))]
    for side in (-1,1):
        out.append(('eye',head@T(side*.057,.02,.133)@S(.018,.014,.013)))
        hip=hips@T(side*.13,0,0)@R(side*.58*p,[1,0,0]);knee=hip@T(0,-.45,0)@R(-max(0,side*p)*.78,[1,0,0]);ankle=knee@T(0,-.44,0)@R(-side*.2*p,[1,0,0]);out.extend([('pants',hip@T(0,-.225,0)@S(.12,.275,.12)),('pants',knee@T(0,-.22,0)@S(.095,.26,.095)),('shoe',ankle@T(0,-.055,.065)@S(.11,.085,.18))])
        shoulder=spine@T(side*.29,.48,0)@R(-side*.5*p,[1,0,0])@R(side*.12,[0,0,1]);elbow=shoulder@T(0,-.36,0)@R(-.26-.16*max(0,side*p),[1,0,0]);wrist=elbow@T(0,-.30,0);out.extend([('coat',shoulder@T(0,-.18,0)@S(.10,.23,.10)),('coat',elbow@T(0,-.15,0)@S(.085,.20,.085)),('skin',wrist@T(0,-.07,0)@S(.07,.105,.065))])
    return out
