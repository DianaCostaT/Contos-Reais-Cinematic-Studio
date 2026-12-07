// GLSL 330-compatible reusable analytic wave functions.
// Include after #version in host shader. Coordinate unit: meters.
vec3 waveSample(vec2 p,float t){
 vec4 k=vec4(.55,1.3,2.7,5.5);
 vec4 a=vec4(.48,.16,.065,.018);
 vec4 w=vec4(.85,1.35,1.9,2.8);
 vec2 d[4]=vec2[4](vec2(1,0),normalize(vec2(.4,1)),normalize(vec2(-.8,.6)),normalize(vec2(.7,-.7)));
 float h=0.;vec2 grad=vec2(0);
 for(int i=0;i<4;i++){float phase=k[i]*dot(d[i],p)-w[i]*t;h+=a[i]*sin(phase);grad+=a[i]*k[i]*cos(phase)*d[i];}
 return vec3(h,grad);
}
vec3 oceanNormal(vec2 p,float t){vec3 s=waveSample(p,t);return normalize(vec3(-s.y,-s.z,1));}
float waterFresnel(vec3 n,vec3 v){return .0204+.9796*pow(1.-clamp(dot(n,v),0.,1.),5.);}
