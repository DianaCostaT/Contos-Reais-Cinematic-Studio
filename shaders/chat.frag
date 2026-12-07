#version 330 core
in vec3 world,normal,color;out vec4 frag;uniform vec3 eye;uniform float time,kind,metal;
float hash(vec3 p){return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453);}
float noise(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(hash(i),hash(i+vec3(1,0,0)),f.x),mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x),mix(hash(i+vec3(0,1,1)),hash(i+vec3(1,1,1)),f.x),f.y),f.z);}
vec3 sun=normalize(vec3(-.6,.38,.45));
vec3 sky(vec3 d){float h=max(d.y,0.);return mix(vec3(.075,.115,.16),vec3(.012,.036,.085),pow(h,.4))+vec3(.62,.80,1.)*pow(max(dot(d,sun),0.),80.)*2.;}
vec3 film(vec3 x){return pow(clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.),vec3(.4545));}
void main(){vec3 v=normalize(eye-world),n=normalize(normal),outc;
if(kind==2.){vec3 d=-v;outc=sky(d);if(d.y>.025){float start=max(0.,(8.-eye.y)/d.y),stepSize=1.3/d.y,trans=1.;vec3 cloud=vec3(0);for(int i=0;i<8;i++){vec3 p=(eye+d*(start+float(i)*stepSize))*.085+vec3(time*.025,0,0);float den=smoothstep(.48,.75,.66*noise(p)+.23*noise(p*2.1)+.11*noise(p*4.3));float a=1.-exp(-den*.42);cloud+=trans*a*mix(vec3(.027,.048,.083),vec3(.17,.22,.28),noise(p+sun));trans*=1.-a;}outc=outc*trans+cloud;}frag=vec4(film(outc),1);return;}
if(kind==1.){float jitter=noise(vec3(world.xz*.19,time*.07))*2.;float a=world.x*.75+time+jitter,b=world.z*1.2-time*1.5+jitter,c=world.x*4.+world.z*3.+time*2.+jitter;n=normalize(vec3(-.12*cos(a)-.14*cos(c),1,-.108*cos(b)-.105*cos(c)));float fr=.02+.98*pow(1.-clamp(dot(n,v),0.,1.),5.);outc=mix(vec3(.008,.037,.056),sky(reflect(-v,n))*.48,fr);outc+=vec3(.62,.80,1.)*pow(max(dot(n,normalize(sun+v)),0.),85.)*.15;outc+=vec3(.035,.05,.07)*smoothstep(.72,.93,noise(vec3(world.xz*1.3,time*.15)));}
else{float nl=max(dot(n,sun),0.),nv=max(dot(n,v),.001),rough=.35;vec3 h=normalize(v+sun);float nh=max(dot(n,h),0.),vh=max(dot(v,h),0.);float a=rough*rough,a2=a*a,den=nh*nh*(a2-1.)+1.;float D=a2/(3.14159*den*den);float k=pow(rough+1.,2.)/8.;float G=nv/(nv*(1.-k)+k)*nl/(nl*(1.-k)+k);vec3 F=mix(vec3(.04),color,metal);F+=(1.-F)*pow(1.-vh,5.);outc=((1.-F)*(1.-metal)*color/3.14159+D*G*F/max(4.*nl*nv,.001))*nl*vec3(2.6,2.9,3.2)+color*.16+sky(reflect(-v,n))*F*.45;}
outc=mix(sky(normalize(world-eye)),outc,exp(-length(eye-world)*(kind==1.? .022:.012)));frag=vec4(film(outc),1);}
