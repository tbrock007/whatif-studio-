// gcc -O3 -march=native -ffast-math -shared -fPIC : lays textured strokes, clipped to the object they belong to
#include <math.h>
#include <stdint.h>
void lay(float*img,const int32_t*gid,int W,int H,int n,const float*S,const float*br,int bw,int bh,int nb){
 for(int k=0;k<n;k++){const float*s=S+k*12; float x=s[0],y=s[1],L=s[2],w=s[3],a=s[4],op=s[8],bend=s[10]; int id=(int)s[9]; const float*B=br+((int)s[11]%nb)*bw*bh;
  float c=cosf(a),q=sinf(a),R=L+w; int x0=fmaxf(0,x-R),x1=fminf(W-1,x+R),y0=fmaxf(0,y-R),y1=fminf(H-1,y+R);
  for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){ float dx=i-x,dy=j-y,u=(dx*c+dy*q)/L,v=(-dx*q+dy*c)/w; v-=bend*(u*u-.3f); if(u<=-1||u>=1||v<=-1||v>=1)continue;
   int p=j*W+i; if(gid[p]!=id)continue; float fu=(u*.5f+.5f)*(bw-1),fv=(v*.5f+.5f)*(bh-1); int iu=fu,iv=fv; if(iu>bw-2)iu=bw-2; if(iv>bh-2)iv=bh-2; fu-=iu;fv-=iv;
   const float*b=B+iv*bw+iu; float t=(b[0]*(1-fu)+b[1]*fu)*(1-fv)+(b[bw]*(1-fu)+b[bw+1]*fu)*fv; t*=op; float*o=img+3*p; o[0]+=(s[5]-o[0])*t;o[1]+=(s[6]-o[1])*t;o[2]+=(s[7]-o[2])*t; } } }
