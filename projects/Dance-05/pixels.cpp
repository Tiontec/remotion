// Tiny CPU rasterizer. Surfaces store premultiplied RGBA, four bytes per pixel.
#include <cmath>
#include <algorithm>
#include <cstdint>
#include <vector>
using namespace std;
using C=uint32_t;
const float pi=3.14159265359f;
static int W,H;
extern "C" void setup(int w,int h){W=w;H=h;}
inline float sat(float a){return clamp(a,0.f,1.f);}
inline float sq(float a){return a*a;}
inline int chan(C p,int i){return (p>>i)&255;}
inline C rgb(float r,float g,float b){return C(clamp(r,0.f,255.f))|(C(clamp(g,0.f,255.f))<<8)|(C(clamp(b,0.f,255.f))<<16)|0xff000000;}
inline C mix(C a,C b,int k){
    constexpr C m=0xff00ff;
    C x=a&m,y=(a>>8)&m;
    return ((x+((((b&m)-x)*k)>>8))&m) | (((y+(((((b>>8)&m)-y)*k)>>8))&m)<<8);
}
inline C sample(const C *src,int w,int h,float x,float y){
    x=clamp(x,0.f,w-1.001f);y=clamp(y,0.f,h-1.001f);
    int ix=x,iy=y,dx=(x-ix)*256,dy=(y-iy)*256;
    const C *p=src+iy*w+ix;
    return mix(mix(p[0],p[1],dx),mix(p[w],p[w+1],dx),dy);
}
inline void over(C &d,C p,int k){
    int a=p>>24;
    if(!a||k<=0)return;
    if(a==255){d=k>=256?p:mix(d,p,k);return;}
    int q=256-((k*(a+1))>>8);constexpr C m=0xff00ff;
    C lo=((d&m)*q+(p&m)*k)>>8;
    C hi=(((d>>8)&m)*q+((p>>8)&m)*k)>>8;
    d=(lo&m)|((hi&m)<<8)|0xff000000;
}
inline float sdf(float x,float y,float w,float h,float r){
    float dx=abs(x)-w+r,dy=abs(y)-h+r;
    return sqrtf(sq(max(dx,0.f))+sq(max(dy,0.f)))+min(max(dx,dy),0.f)-r;
}
#define LOOP(x0,y0,x1,y1) for(int y=max(0,int(y0)),ey=min(H,int(y1)+1);y<ey;y++)for(int x=max(0,int(x0)),ex=min(W,int(x1)+1);x<ex;x++)
extern "C" void draw(C*d,const C*src,int w,int h,float cx,float cy,float bw,float bh,float r,float rot,float alpha,float ax,float ay,float uw,float vh){
    float c=cosf(rot),s=sinf(rot),xw=(abs(c)*bw+abs(s)*bh)*.5f,yh=(abs(c)*bh+abs(s)*bw)*.5f;
    float kx=uw*w/bw,ky=vh*h/bh;
    float xx=ax*w-.5f,yy=ay*h-.5f;
    int al=sat(alpha)*256+.5f;
    LOOP(cx-xw-1,cy-yh-1,cx+xw+1,cy+yh+1){
        float u=(x+.5f-cx)*c+(y+.5f-cy)*s,v=(y+.5f-cy)*c-(x+.5f-cx)*s;
        if(abs(u)>bw*.5f||abs(v)>bh*.5f)continue;
        int a=al;
        if(r>0&&abs(u)>bw*.5f-r-1&&abs(v)>bh*.5f-r-1)a*=sat(.5f-sdf(u,v,bw*.5f,bh*.5f,r));
        over(d[x+y*W],sample(src,w,h,xx+u*kx,yy+v*ky),a);
    }
}
extern "C" void rect(C*d,float cx,float cy,float w,float h,float r,float stroke,C color,float alpha){
    w/=2;h/=2; float out=.5f*stroke+1;
    LOOP(cx-w-out,cy-h-out,cx+w+out,cy+h+out){
        float u=x+.5f-cx,v=y+.5f-cy;
        if(stroke && abs(u)<w-r-out&&abs(v)<h-r-out)continue;
        float a=sdf(u,v,w,h,r);
        float cov=sat(.5f-(stroke?abs(a)-.5f*stroke:a)); if(cov>0)over(d[x+y*W],color,256*alpha*cov);
    }
}
extern "C" void line(C*d,float x0,float y0,float x1,float y1,float w,C color,float alpha){
    float dx=x1-x0,dy=y1-y0,L=1.f/max(dx*dx+dy*dy,.001f),pad=w*.5f+1;
    LOOP(min(x0,x1)-pad,min(y0,y1)-pad,max(x0,x1)+pad,max(y0,y1)+pad){
        float u=x+.5f-x0,v=y+.5f-y0,t=sat((u*dx+v*dy)*L);
        float a=sat(w*.5f+.5f-sqrtf(sq(u-t*dx)+sq(v-t*dy)));
        if(a>0) over(d[x+y*W],color,256*alpha*a);
    }
}
extern "C" void shade(C*d,C color,float t,float m,float b){
    for(int y=0;y<H;y++){
        float p=2*(y+.5f)/H-1;int a=int(256*sat(m+(p<0?t-m:b-m)*p*p));
        if(a)for(int i=y*W;i<(y+1)*W;i++)d[i]=mix(d[i],color,a);
    }
}
extern "C" void blend(C*d,const C*src,float k){
    int a=int(256*sat(k));for(int i=0;i<W*H;i++)d[i]=mix(d[i],src[i],a);
}
// Snell-inspired screen-space refraction. Sample the unmodified scene and
// displace along the rounded surface normal. Type is composited afterwards.
extern "C" void glass(C*d,float cx,float cy,float w,float h,float r,float phase,float power,float alpha,float tint){
    static vector<C> buf;buf.assign(d,d+W*H);
    w*=.5;h*=.5;
    float cxPhase=cosf(phase),syPhase=sinf(phase),depth=max(.25f,min(r*.42f,48.f*W/1080.f));
    LOOP(cx-w-3,cy-h-3,cx+w+3,cy+h+3){
        float u=x+.5f-cx,v=y+.5f-cy;
        float nx=u-clamp(u,r-w,w-r),ny=v-clamp(v,r-h,h-r),nl=sqrtf(nx*nx+ny*ny);
        float l=r-nl; if(l< -1.6f)continue;
        float inv=1.f/max(.01f,nl);nx*=inv;ny*=inv;
        float rim=sat(1-l/depth),lens=(.062f+.05f*rim)*power;
        float a=power*depth*(rim*rim*1.04f-.25f*rim);
        float sx=x-u*lens-a*nx,sy=y-v*lens-a*ny;
        float chroma=rim*power*min(1.8f,r*.026f);
        C p=sample(buf.data(),W,H,sx,sy);
        if(chroma>.08f)p=(p&0xff00ff00)|(sample(buf.data(),W,H,sx+nx*chroma,sy+ny*chroma)&255)|(sample(buf.data(),W,H,sx-nx*chroma,sy-ny*chroma)&0xff0000);
        float spec=nx*cxPhase+ny*syPhase;
        float white=.04f+.10f*sq(sat(-v/h))+.40f*sq(rim)*sq(spec)+
            .75f*sat(1-abs(l-.7f)/1.7f)*(.27f+.73f*abs(spec));
        float dark=tint+.38f*sat(1-abs(l-3.8f)/3)*(.8f-.35f*spec)+.09f*rim;
        float f=(1-white)*(1-dark);
        C c=rgb(chan(p,0)*f+white*244,chan(p,8)*f+white*250,chan(p,16)*f+white*255);
        over(d[x+y*W],c,256*alpha*sat(l+1.f));
    }
}
// Soft drop shadow extending from the edge of the tilted print.
extern "C" void shadow(C*d,float cx,float cy,float bw,float bh,float rad,float rot,float opacity,float blur){
  float c=cosf(rot),s=sinf(rot),w=.5f*bw,h=.5f*bh;
  float xw=abs(c)*w+abs(s)*h+blur,yh=abs(c)*h+abs(s)*w+blur;
  LOOP(cx-xw-1,cy-yh-1,cx+xw+1,cy+yh+1){
    float u=x+.5f-cx,v=y+.5f-cy;
    float l=sdf(u*c+v*s,v*c-u*s,w,h,rad);
    float k=sat(l/blur);k=1-k*(2-k);
    if(k>0)over(d[x+y*W],0xff391e09,256*opacity*k);
  }
}
// Expanding circular or oblique traveling matte. Pixel units.
extern "C" void wipe(C*d,const C*src,float cx,float cy,float R,float feather,float dx,float dy){
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){
        float u=x-cx,v=y-cy;
        float dist=dx||dy ? dx*u+dy*v : sqrtf(u*u+v*v);
        float q=sat(.5f+(R-dist)/feather);q=q*q*(3-2*q);
        int i=y*W+x;
        if(q>0)d[i]=q>=1?src[i]:mix(d[i],src[i],256*q);
    }
}
extern "C" void tween(C*out,const C*a,const C*b,int len,float k){
    int f=256*sat(k);
    for(int i=0;i<len;++i)out[i]=mix(a[i],b[i],f);
}
