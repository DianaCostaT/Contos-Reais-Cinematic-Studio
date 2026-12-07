const float PI=3.14159265;
vec3 fresnelSchlick(float c,vec3 f0){return f0+(1.-f0)*pow(1.-clamp(c,0.,1.),5.);}
vec3 directPBR(vec3 n,vec3 v,vec3 l,vec3 base,float metal,float rough,vec3 radiance){
 float nv=max(dot(n,v),0.001),nl=max(dot(n,l),0.);
 vec3 h=normalize(v+l+vec3(0.000001));float nh=max(dot(n,h),0.),vh=max(dot(v,h),0.);
 float a=pow(clamp(rough,.045,1.),2.),a2=a*a;
 float den=nh*nh*(a2-1.)+1.;float D=a2/(PI*den*den);
 float k=pow(rough+1.,2.)/8.;
 float G=nv/(nv*(1.-k)+k)*nl/(nl*(1.-k)+k);
 vec3 F=fresnelSchlick(vh,mix(vec3(.04),base,metal));
 return ((1.-F)*(1.-metal)*base/PI+D*G*F/max(4.*nv*nl,.001))*radiance*nl;
}
vec3 acesApprox(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
