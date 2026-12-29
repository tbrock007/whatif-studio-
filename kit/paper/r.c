#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
typedef struct{float x,y,z,u,v;}V;
typedef struct{const unsigned char*p;int w,h;}T;
static float*zb,*sm;static int*ib;static float*uvb;static int CW,CH;
#define SM 3072
/* quads: n*4*3 world, uv fixed; cam: right,up,fwd,pos,focal(px) */
static inline float dot(const float*a,const float*b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
static void ras(V*a,V*b,V*c,int id,int W,int H,int y0,int y1,float*Z,int*I,float*U,int persp){
 float ar=(b->x-a->x)*(c->y-a->y)-(b->y-a->y)*(c->x-a->x); if(fabsf(ar)<1e-6)return; float ia=1/ar;
 int x0=fmaxf(0,floorf(fminf(a->x,fminf(b->x,c->x)))),x1=fminf(W-1,ceilf(fmaxf(a->x,fmaxf(b->x,c->x))));
 int Y0=fmaxf(y0,floorf(fminf(a->y,fminf(b->y,c->y)))),Y1=fminf(y1-1,ceilf(fmaxf(a->y,fmaxf(b->y,c->y))));
 for(int y=Y0;y<=Y1;y++){float py=y+.5f;for(int x=x0;x<=x1;x++){float px=x+.5f;
  float w1=((px-a->x)*(c->y-a->y)-(py-a->y)*(c->x-a->x))*ia, w2=((b->x-a->x)*(py-a->y)-(b->y-a->y)*(px-a->x))*ia,w0=1-w1-w2;
  if(w0<-1e-5f||w1<-1e-5f||w2<-1e-5f)continue; float z=w0*a->z+w1*b->z+w2*c->z; int k=y*W+x;
  if(persp){ if(z>Z[k]){Z[k]=z;I[k]=id;U[2*k]=(w0*a->u+w1*b->u+w2*c->u)/z;U[2*k+1]=(w0*a->v+w1*b->v+w2*c->v)/z;} }
  else if(z<Z[k])Z[k]=z; }}}
void render(int n,const float*q,const int*tex,const int*flag,const unsigned char**tp,const int*tw,const int*th,const float*cam,const float*light,const float*amb,int W,int H,unsigned char*out){
 /* flag 1=emissive 2=no cast */
 int N=W*H; if(CW!=W||CH!=H){free(zb);free(ib);free(uvb);zb=malloc(4L*N);ib=malloc(4L*N);uvb=malloc(8L*N);if(!sm)sm=malloc(4L*SM*SM);CW=W;CH=H;}
 const float*R=cam,*U=cam+3,*F=cam+6,*P=cam+9;float foc=cam[12];
 const float*LR=light,*LU=light+3,*LF=light+6,*LP=light+9;float ext=light[12];const float*LC=light+13;
 V*sv=malloc(sizeof(V)*n*4);V*cv=malloc(sizeof(V)*n*8);int*cn=malloc(4*n);float*nm=malloc(12*n);
 static const float qu[4]={0,1,1,0},qv[4]={1,1,0,0};
 for(int i=0;i<n;i++){const float*a=q+i*12;V t[5];float e1[3],e2[3],nn[3];
  for(int k=0;k<3;k++){e1[k]=a[6+k]-a[k];e2[k]=a[9+k]-a[3+k];}
  nn[0]=e1[1]*e2[2]-e1[2]*e2[1];nn[1]=e1[2]*e2[0]-e1[0]*e2[2];nn[2]=e1[0]*e2[1]-e1[1]*e2[0];float l=sqrtf(dot(nn,nn))+1e-9f;for(int k=0;k<3;k++)nm[3*i+k]=nn[k]/l;
  for(int j=0;j<4;j++){float d[3]={a[3*j]-P[0],a[3*j+1]-P[1],a[3*j+2]-P[2]};t[j]=(V){dot(d,R),dot(d,U),dot(d,F),qu[j],qv[j]};
   float g[3]={a[3*j]-LP[0],a[3*j+1]-LP[1],a[3*j+2]-LP[2]};sv[4*i+j]=(V){(dot(g,LR)/ext*.5f+.5f)*SM,(dot(g,LU)/ext*.5f+.5f)*SM,dot(g,LF),0,0};}
  int m=0;for(int j=0;j<4;j++){V A=t[j],B=t[(j+1)&3];float nr=.15f;if(A.z>nr)cv[8*i+m++]=A;if((A.z>nr)!=(B.z>nr)){float s=(nr-A.z)/(B.z-A.z);cv[8*i+m++]=(V){A.x+(B.x-A.x)*s,A.y+(B.y-A.y)*s,nr,A.u+(B.u-A.u)*s,A.v+(B.v-A.v)*s};}}
  cn[i]=m;for(int j=0;j<m;j++){V*v=cv+8*i+j;float iz=1/v->z;v->x=W*.5f+v->x*foc*iz;v->y=H*.5f-v->y*foc*iz;v->u*=iz;v->v*=iz;v->z=iz;}}
 int BN=32;
 #pragma omp parallel for schedule(dynamic)
 for(int b=0;b<BN;b++){int y0=(long)SM*b/BN,y1=(long)SM*(b+1)/BN;for(int k=y0*SM;k<y1*SM;k++)sm[k]=1e9;
  for(int i=0;i<n;i++)if(!(flag[i]&2)){V*s=sv+4*i;ras(s,s+1,s+2,i,SM,SM,y0,y1,sm,0,0,0);ras(s,s+2,s+3,i,SM,SM,y0,y1,sm,0,0,0);}}
 #pragma omp parallel for schedule(dynamic)
 for(int b=0;b<BN;b++){int y0=(long)H*b/BN,y1=(long)H*(b+1)/BN;for(int k=y0*W;k<y1*W;k++){zb[k]=0;ib[k]=-1;}
  for(int i=0;i<n;i++)for(int j=2;j<cn[i];j++)ras(cv+8*i,cv+8*i+j-1,cv+8*i+j,i,W,H,y0,y1,zb,ib,uvb,1);}
 static const float pd[32]={-.94f,-.4f,.95f,-.77f,-.09f,-.93f,.34f,.29f,-.92f,.46f,-.82f,-.88f,-.38f,.28f,.97f,.76f,.44f,-.98f,.54f,-.47f,-.26f,-.42f,.79f,.19f,-.24f,1.f,-.81f,.91f,.2f,.79f,.14f,-.14f};
 #pragma omp parallel for schedule(dynamic,16)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){int k=y*W+x,i=ib[k];unsigned char*o=out+3*k;if(i<0){o[0]=amb[4]*255;o[1]=amb[5]*255;o[2]=amb[6]*255;continue;}
  const unsigned char*tx=tp[tex[i]];int w=tw[tex[i]],h=th[tex[i]];float u=uvb[2*k]*w-.5f,v=uvb[2*k+1]*h-.5f;int a=floorf(u),b=floorf(v);float fu=u-a,fv=v-b;
  int a1=a+1,b1=b+1;if(a<0)a=0;if(b<0)b=0;if(a1<0)a1=0;if(b1<0)b1=0;if(a>=w)a=w-1;if(a1>=w)a1=w-1;if(b>=h)b=h-1;if(b1>=h)b1=h-1;float c[3];
  for(int j=0;j<3;j++)c[j]=(tx[3*(b*w+a)+j]*(1-fu)+tx[3*(b*w+a1)+j]*fu)*(1-fv)+(tx[3*(b1*w+a)+j]*(1-fu)+tx[3*(b1*w+a1)+j]*fu)*fv;
  if(flag[i]&1){for(int j=0;j<3;j++)o[j]=c[j];continue;}
  float iz=1/zb[k],vx=(x+.5f-W*.5f)*iz/foc,vy=(H*.5f-y-.5f)*iz/foc,p[3],nn[3]={nm[3*i],nm[3*i+1],nm[3*i+2]};
  for(int j=0;j<3;j++)p[j]=P[j]+R[j]*vx+U[j]*vy+F[j]*iz; float dv[3]={P[0]-p[0],P[1]-p[1],P[2]-p[2]};if(dot(dv,nn)<0)for(int j=0;j<3;j++)nn[j]=-nn[j];
  float ld=-dot(nn,LF),s=0;
  if(ld>0){float g[3];for(int j=0;j<3;j++)g[j]=p[j]+nn[j]*.012f-LP[j];float sx=(dot(g,LR)/ext*.5f+.5f)*SM,sy=(dot(g,LU)/ext*.5f+.5f)*SM,sz=dot(g,LF);
   /* blocker search for soft penumbra */ float bl=0;int bc=0;for(int j=0;j<16;j+=2){int X=sx+pd[2*j]*34,Y=sy+pd[2*j+1]*34;if(X>=0&&Y>=0&&X<SM&&Y<SM&&sm[Y*SM+X]<sz-.02f){bl+=sm[Y*SM+X];bc++;}}
   if(!bc)s=1;else{float rad=(sz-bl/bc)*42;if(rad<2.5f)rad=2.5f;if(rad>60)rad=60;unsigned hs=(x*73856093u)^(y*19349663u);float an=(hs%1000)*.0062832f,cs=cosf(an),sn=sinf(an);
    for(int j=0;j<16;j++){float dx=pd[2*j]*cs-pd[2*j+1]*sn,dy=pd[2*j]*sn+pd[2*j+1]*cs;int X=sx+dx*rad,Y=sy+dy*rad;if(X<0||Y<0||X>=SM||Y>=SM||sm[Y*SM+X]>=sz-.012f-rad*.0006f)s+=1.f/16;}}
   }
  /* screen-space occlusion */ float oc=0;{unsigned hs=(x*83492791u)^(y*2971215073u);float an=(hs%1000)*.0062832f,cs=cosf(an),sn=sinf(an);float pr=.16f*foc/iz;for(int j=0;j<10;j++){float dx=(pd[2*j]*cs-pd[2*j+1]*sn)*pr,dy=(pd[2*j]*sn+pd[2*j+1]*cs)*pr;int X=x+dx,Y=y+dy;if(X<0||Y<0||X>=W||Y>=H)continue;float z2=zb[Y*W+X];if(z2<=0)continue;float D=1/z2,qx=(X+.5f-W*.5f)*D/foc,qy=(H*.5f-Y-.5f)*D/foc,d[3];for(int m=0;m<3;m++)d[m]=P[m]+R[m]*qx+U[m]*qy+F[m]*D-p[m];float l=sqrtf(dot(d,d))+1e-5f,cc=dot(d,nn)/l;if(cc>.12f&&l<.4f)oc+=cc*(1-l/.4f);}oc=1-oc*.13f;if(oc<.35f)oc=.35f;}
  float up=.5f+.5f*nn[2],fill=dot(nn,(float[3]){.55f,-.75f,.35f});if(fill<0)fill=0;
  for(int j=0;j<3;j++){float li=LC[j]*(ld>0?ld:0)*s+(amb[j]*(.72f+.42f*up)+fill*amb[3]*(j==2?1.15f:j==1?1.f:.88f))*oc;float r=c[j]*li;r=r>200?200+55*(1-expf(-(r-200)/55)):r;o[j]=r>255?255:r;}
 }
 free(sv);free(cv);free(cn);free(nm);
}