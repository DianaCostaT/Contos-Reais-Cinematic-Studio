"""Deterministic motion presets, independent of rendering backend."""
import math
def flight(t, speed=12, radius=65):
    a=t*speed/radius
    return (radius*math.sin(a),radius*(1-math.cos(a)),12+1.5*math.sin(t*.4)), (0, .22*math.sin(a), a)
def walk(t, speed=1.4):
    a=math.tau*t*1.8
    return {"position":(0,t*speed,.035*math.cos(2*a)),"left_hip":.55*math.sin(a),"right_hip":-.55*math.sin(a),"left_arm":-.4*math.sin(a),"right_arm":.4*math.sin(a)}
def sail(t,speed=2):
    return (0,t*speed,.28*math.sin(t*1.2)),(.08*math.sin(t*.8),.07*math.cos(t*1.2),0)
def camera(t, target, mode="orbit"):
    x,y,z=target
    if mode=="orbit": return (x+9*math.cos(t*.25),y+9*math.sin(t*.25),z+3)
    if mode=="chase": return (x+3,y-10,z+3)
    if mode=="close": return (x+2,y+3,z+1)
    if mode=="wide": return (x+20,y-25,z+12)
    raise ValueError(mode)
