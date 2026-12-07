// Height fog integrated along a straight segment; not full cloud ray marching.
vec3 heightFog(vec3 color,vec3 fogColor,vec3 from,vec3 to,float density,float falloff){
 vec3 ray=to-from;float optical=0.;
 for(int i=0;i<12;i++){float u=(float(i)+.5)/12.;optical+=density*exp(-max(mix(from.z,to.z,u),0.)*falloff);}
 return mix(fogColor,color,exp(-optical*length(ray)/12.));
}
