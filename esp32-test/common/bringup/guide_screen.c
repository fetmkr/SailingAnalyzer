#include "guide.h"
#include "guide_labels.h"
#include <math.h>
#include <string.h>
#include <stdlib.h>

_Static_assert(sizeof captions / sizeof captions[0] == GUIDE_COUNT, "guide captions");
static uint8_t *canvas;

static void pixel(int x, int y)
{
    if ((unsigned)x<128 && (unsigned)y<64) canvas[(y>>3)*128+x] |= 1u<<(y&7);
}

static void line(int x, int y, int ex, int ey)
{
    int dx=abs(ex-x), dy=-abs(ey-y), sx=x<ex?1:-1, sy=y<ey?1:-1, err=dx+dy;
    for (;;) {
        pixel(x,y);
        if (x==ex && y==ey) break;
        int v=2*err;
        if (v>=dy) { err+=dy; x+=sx; }
        if (v<=dx) { err+=dx; y+=sy; }
    }
}

static void digit(int x, int n)
{
    static const uint8_t bits[][5]={
        {7,5,5,5,7},{2,6,2,2,7},{7,1,7,4,7},{7,1,7,1,7},
        {5,5,7,1,1},{7,4,7,1,7},{7,4,7,5,7},{7,1,1,1,1},
    };
    for (int y=0;y<5;y++) for(int j=0;j<3;j++)
        if(bits[n][y]&(4>>j)) line(x+j*2,1+y*2,x+j*2+1,1+y*2),
                              line(x+j*2,2+y*2,x+j*2+1,2+y*2);
}

// Project a rigid 100 x 78 board. Ring = buzzer, bright tab = USB.
// The camera looks slightly down, so face up and face down remain distinct.
typedef struct { float x,y,z; } vec;
static vec right,up;
static void segment(float x1, float y1, float x2, float y2, float z)
{
    line(24+lroundf(right.x*x1+right.y*y1+right.z*z),
         36-lroundf(up.x*x1+up.y*y1+up.z*z),
         24+lroundf(right.x*x2+right.y*y2+right.z*z),
         36-lroundf(up.x*x2+up.y*y2+up.z*z));
}

static void box(float x, float y, float w, float h, float z)
{
    segment(x,y,x+w,y,z);segment(x+w,y,x+w,y+h,z);
    segment(x+w,y+h,x,y+h,z);segment(x,y+h,x,y,z);
}

static void board(guide_step_t s, uint32_t elapsed)
{
    const float pi=3.14159265f;
    float u=(float)(elapsed%2300)/1800.0f;
    float angle=(u>=1?pi:0.5f*pi*(1-cosf(pi*u)));
    if (s==GUIDE_UNROLL || s==GUIDE_UNPITCH || s==GUIDE_UNYAW) angle=pi-angle;
    float a=0,b=0,c=0;
    if (s==GUIDE_FLAT) a=-pi/2;
    if (s==GUIDE_DOWN) a=pi/2;
    if (s==GUIDE_SIDE) c=pi/2;
    if (s==GUIDE_ROLL || s==GUIDE_UNROLL) c=-angle;
    if (s==GUIDE_PITCH || s==GUIDE_UNPITCH) a=-angle;
    if (s==GUIDE_YAW || s==GUIDE_UNYAW) b=angle;
    float ca=cosf(a),sa=sinf(a),cb=cosf(b),sb=sinf(b),cc=cosf(c),sc=sinf(c);
    // Only one axis rotates at a time. View elevation ~21 degrees.
    right=(vec){cb*cc,-sc,sb};
    up=(vec){0.93f*sc+0.37f*sb,0.93f*ca*cc-0.37f*sa,-0.93f*sa-0.37f*ca*cb};
    float visible=0.37f*(-sa)+0.93f*ca*cb;
    box(-17,-13,34,26,0);box(-17,-13,34,26,-1.5f);
    for(int j=0;j<3;j++) box(2,-16+j,6,1,0);
    if (visible>0) {
        box(-14,1,6,8,0);box(-13,2,4,6,0);box(-2,1,4,4,0);
        for(int i=0;i<20;i++) {
            float t=i*pi/10,t2=(i+1)*pi/10;
            segment(11+4*cosf(t),-6+4*sinf(t),11+4*cosf(t2),-6+4*sinf(t2),2);
        }
        segment(10,-6,12,-6,2);
    } else {
        // microSD holder on back
        box(-2,-5,10,10,-2);segment(-2,2,8,2,-2);
    }
}

void render_guide(uint8_t fb[1024], const guide_t *g, uint32_t now)
{
    canvas=fb;
    memset(fb,0,1024);
    guide_step_t s=g->step;
    if ((unsigned)s>=GUIDE_COUNT) return;
    static const uint8_t stage[]={1,2,3,4,5,5,6,6,7,7};
    int n=s<GUIDE_CHECK?stage[s]:s==GUIDE_WAIT?0:7;
    digit(2,n);line(11,10,15,1);digit(19,7);
    for (int i=0;i<7;i++) {
        int x=31+i*9;
        line(x,6,x+5,6);
        if(i<n) for(int y=3;y<9;y++) line(x,y,x+5,y);
    }
    // M and live field quality (0...3). A dash means no recent report.
    line(98,9,98,2);line(98,2,101,6);line(101,6,104,2);line(104,2,104,9);
    if(g->mag>=0 && g->mag<=3 && now-g->last_mag<200) digit(109,g->mag);
    else line(109,6,114,6);
    line(118,10,121,1); digit(122,3);
    if(s<=GUIDE_CHECK || s==GUIDE_WAIT) board(s,now-g->since);
    else if(s==GUIDE_DONE || s==GUIDE_SAVE){
        for (int d=0;d<3;d++) {line(8,36+d,19,46+d);line(19,46+d,40,24+d);}
    } else {
        for(int i=22;i<=25;i++){line(i,24,i,39);line(i,44,i,47);}
    }
    for(int row=0;row<2;row++) for(int y=0;y<18;y++) for(int x=0;x<76;x++)
        if(captions[s][row][y*10+x/8] & (128u>>(x&7))) pixel(51+x,16+row*22+y);
    for (int x=0;x<128;x++) {
        pixel(x,63);
        if (x*100u < 128u*g->progress) {pixel(x,61);pixel(x,62);}
    }
}
