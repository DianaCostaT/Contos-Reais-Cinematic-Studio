#version 330 core
layout(location=0) in vec3 p;layout(location=1) in vec3 n;layout(location=2) in vec3 c;
uniform mat4 model,vp;uniform float time,kind;out vec3 world,normal,color;
void main(){vec4 w=model*vec4(p,1);if(kind==1.)w.y+=.16*sin(w.x*.75+time)+.09*sin(w.z*1.2-time*1.5)+.035*sin(w.x*4.+w.z*3.+time*2.);world=w.xyz;normal=normalize(mat3(transpose(inverse(model)))*n);color=c;gl_Position=vp*w;}
