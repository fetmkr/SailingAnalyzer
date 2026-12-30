#include "screen.h"
#include <math.h>
#include <stdio.h>
#include <string.h>

// One 128x64 SSD1306 frame, vertical bits. No font or graphics runtime.
static uint8_t *buf;
static void dot(int x,int y)
{
    if ((unsigned)x<128 && (unsigned)y<64) buf[128*(y/8)+x] |= 1u<<(y%8);
}
// Native pixel grids. Use two-pixel stems and bars at both sizes, with
// individual diagonal steps and rounded corners. Bit 0 is the right edge.
static const uint16_t nav_digits[10][19] = {
    {0x078,0x0fc,0x1ce,0x387,0x303,0x303,0x303,0x303,0x303,0x303,0x303,0x303,0x303,0x303,0x303,0x387,0x1ce,0x0fc,0x078}, // 0
    {0x018,0x038,0x078,0x0f8,0x1d8,0x198,0x018,0x018,0x018,0x018,0x018,0x018,0x018,0x018,0x018,0x018,0x018,0x1fe,0x1fe}, // 1
    {0x078,0x0fc,0x1ce,0x387,0x303,0x003,0x003,0x007,0x00e,0x01c,0x038,0x070,0x0e0,0x1c0,0x380,0x300,0x300,0x3ff,0x3ff}, // 2
    {0x078,0x0fc,0x1ce,0x387,0x303,0x003,0x007,0x00e,0x07c,0x07c,0x00e,0x007,0x003,0x003,0x303,0x387,0x1ce,0x0fc,0x078}, // 3
    {0x00c,0x01c,0x03c,0x03c,0x06c,0x06c,0x0cc,0x0cc,0x18c,0x18c,0x30c,0x30c,0x3ff,0x3ff,0x00c,0x00c,0x00c,0x00c,0x00c}, // 4
    {0x3ff,0x3ff,0x300,0x300,0x300,0x300,0x3f0,0x3fc,0x00e,0x007,0x003,0x003,0x003,0x003,0x303,0x387,0x1ce,0x0fc,0x078}, // 5
    {0x03c,0x07c,0x0e0,0x1c0,0x380,0x300,0x300,0x338,0x37c,0x3ce,0x387,0x303,0x303,0x303,0x303,0x387,0x1ce,0x0fc,0x078}, // 6
    {0x3ff,0x3ff,0x003,0x007,0x006,0x00e,0x00c,0x01c,0x018,0x038,0x030,0x070,0x060,0x0e0,0x0c0,0x1c0,0x180,0x180,0x180}, // 7
    {0x078,0x0fc,0x1ce,0x387,0x303,0x303,0x387,0x1ce,0x0fc,0x0fc,0x1ce,0x387,0x303,0x303,0x303,0x387,0x1ce,0x0fc,0x078}, // 8
    {0x078,0x0fc,0x1ce,0x387,0x303,0x303,0x303,0x303,0x387,0x1cf,0x0fb,0x073,0x003,0x003,0x007,0x00e,0x01c,0x0f8,0x0f0}, // 9
};

static const uint8_t aux_digits[10][14] = {
    {0x3c,0x7e,0xe7,0xc3,0xc3,0xc3,0xc3,0xc3,0xc3,0xc3,0xc3,0xe7,0x7e,0x3c}, // 0
    {0x0c,0x1c,0x3c,0x6c,0x0c,0x0c,0x0c,0x0c,0x0c,0x0c,0x0c,0x0c,0x7e,0x7e}, // 1
    {0x3c,0x7e,0xe7,0xc3,0x03,0x07,0x0e,0x1c,0x38,0x70,0xe0,0xc0,0xff,0xff}, // 2
    {0x3c,0x7e,0xe7,0xc3,0x03,0x07,0x3e,0x3e,0x07,0x03,0xc3,0xe7,0x7e,0x3c}, // 3
    {0x06,0x0e,0x0e,0x1e,0x36,0x36,0x66,0x66,0xc6,0xff,0xff,0x06,0x06,0x06}, // 4
    {0xff,0xff,0xc0,0xc0,0xf8,0xfe,0x07,0x03,0x03,0x03,0xc3,0xe7,0x7e,0x3c}, // 5
    {0x1e,0x3e,0x70,0xe0,0xc0,0xdc,0xfe,0xe7,0xc3,0xc3,0xc3,0xe7,0x7e,0x3c}, // 6
    {0xff,0xff,0x03,0x07,0x06,0x0e,0x0c,0x1c,0x18,0x38,0x30,0x70,0x60,0x60}, // 7
    {0x3c,0x7e,0xe7,0xc3,0xc3,0xe7,0x7e,0x7e,0xe7,0xc3,0xc3,0xe7,0x7e,0x3c}, // 8
    {0x3c,0x7e,0xe7,0xc3,0xc3,0xc3,0xe7,0x7f,0x3b,0x03,0x07,0x0e,0x7c,0x78}, // 9
};

static void label(int x,int y,const char *s)
{
    static const char symbols[]="HDGM COTSkntVmAhPa*~ELI";
    static const uint8_t rows[][7]={
      {17,17,17,31,17,17,17},{30,17,17,17,17,17,30},{14,17,16,23,17,17,15},
      {17,27,21,21,17,17,17},{0},{14,17,16,16,16,17,14},{14,17,17,17,17,17,14},
      {31,4,4,4,4,4,4},{15,16,16,14,1,1,30},{16,16,18,20,24,20,18},
      {0,0,30,17,17,17,17},{8,8,30,8,8,8,6},{17,17,17,17,17,10,4},
      {0,0,26,21,21,21,21},{14,17,17,31,17,17,17},{16,16,30,17,17,17,17},
      {30,17,17,30,16,16,16},{0,0,14,1,15,17,15},{6,9,9,6,0,0,0},{0,0,9,21,18,0,0},
      {31,16,16,30,16,16,31},{16,16,16,16,16,16,31},{31,4,4,4,4,4,31}
    };
    for(;*s;s++,x+=6){
        const char *p=strchr(symbols,*s);
        if(!p) continue;
        for(int j=0;j<7;j++) for(int i=0;i<5;i++)
            if(rows[p-symbols][j] & (16>>i)) dot(x+i,y+j);
    }
}
// A decimal point needs less side bearing than a full-width numeral.
static int gap_before(const char *s, const char *p, bool compact)
{
    if (p == s) return 0;
    return (compact || *p == '.' || p[-1] == '.') ? 1 : 2;
}

static void number(int left, int right, int y, bool nav, const char *s)
{
    int w = nav ? 10 : 8, h = nav ? 19 : 14;
    int width = 0;
    for (const char *p = s; *p; ++p)
        width += gap_before(s,p,y==32) + (*p == '.' ? 2 : w);
    if (width > right-left) {
        s = "--";
        width = 2*w + 2;
    }
    int x = left + (right-left-width)/2;
    for (const char *p = s; *p; ++p) {
        x += gap_before(s,p,y==32);
        if (*p == '.') {
            for (int j = h-2; j < h; ++j) {
                dot(x,y+j);
                dot(x+1,y+j);
            }
            x += 2;
            continue;
        }
        for (int j = 0; j < h; ++j) {
            unsigned d = (unsigned)(*p - '0');
            unsigned bits;
            if (d < 10) bits = nav ? nav_digits[d][j] : aux_digits[d][j];
            else if (*p == '+' && j >= h/2-4 && j < h/2+4 && j != h/2-1 && j != h/2)
                bits = 3u << (w/2-1);
            else bits = (j == h/2-1 || j == h/2) ? (1u << w)-1 : 0;
            for (int i = 0; i < w; ++i)
                if (bits & (1u << (w-1-i))) dot(x+i,y+j);
        }
        x += w;
    }
}

static void bearing(int x, int y, bool large, float a)
{
    char s[10] = "---";
    if (isfinite(a) && a >= 0 && a <= 360)
        snprintf(s,sizeof s,"%03d",(int)(a+0.5f)%360);
    int end = x + (large ? 37 : 29);
    number(x,end,y,large,s);
    label(end,y,"*");
}

static void tilt(int x, float a)
{
    char s[16] = "--";
    if (isfinite(a) && fabsf(a) <= 180.0f) {
        int rounded = (int)lroundf(a);
        if (rounded) snprintf(s,sizeof s,"%+d",rounded);
        else strcpy(s,"0");
    }
    // A signed three-digit heel needs the compact glyphs.
    bool large = strlen(s) < 4;
    number(x,x+(large ? 37 : 38),large ? 9 : 11,large,s);
    int degree_x = large ? 19 + 6*(int)strlen(s) : 38;
    label(x+degree_x,large ? 9 : 11,"*");
}

static void value(int left, int end, int y, float v, int decimals)
{
    char s[16] = "--";
    if (isfinite(v) && v > -1000 && v < 10000)
        snprintf(s,sizeof s,"%.*f",decimals,(double)v);
    number(left,end,y,false,s);
}

// Two compact lines per caption leave all three live readings 14 pixels tall.
static void mini(int x,int y,const char *s)
{
    static const char glyphs[]="COGSATknm*";
    static const uint8_t rows[][5]={
        {7,4,4,4,7},{7,5,5,5,7},{7,4,4,5,7},{7,4,7,1,7},{2,5,7,5,5},
        {7,2,2,2,2},{4,4,5,6,5},{0,0,6,5,5},{0,0,7,7,5},{2,5,2,0,0}
    };
    for(;*s;s++,x+=4){
        const char *p=strchr(glyphs,*s);
        if(!p) continue;
        for(int j=0;j<5;j++) for(int i=0;i<3;i++)
            if(rows[p-glyphs][j]&(4>>i)) dot(x+i,y+j);
    }
}

static void gps_row(const display_data_t *d)
{
    mini(0,32,"COG");mini(2,40,"*T");
    char course[8]="---";
    if(isfinite(d->cog) && d->cog>=0 && d->cog<=360)
        snprintf(course,sizeof course,"%03u",(unsigned)(d->cog+0.5f)%360u);
    number(13,41,32,false,course);
    mini(43,32,"SOG");mini(45,40,"kn");
    value(56,85,32,d->sog, d->sog<9.95f ? 2 : d->sog<99.95f ? 1 : 0);
    mini(86,32,"ACC");label(89,38,"m");
    float m=d->ehpe_m;
    value(99,128,32,m,m<9.995f ? 2 : m<99.95f ? 1 : 0);
}

void render_screen(uint8_t fb[1024],const display_data_t *d)
{
    buf=fb;
    memset(buf,0,1024);
    label(5,0,"HDG M"); label(52,0,"HEEL"); label(92,0,"PITCH");
    // Local caution threshold. Retain the live bearing when uncertainty rises.
    if (isfinite(d->hdg) && (d->hdg_from_geo || d->heading_error_deg >= 10.0f)) label(36,0,"~");
    bearing(0,9,true,d->hdg);
    tilt(43,d->heel);
    tilt(85,d->pitch);

    gps_row(d);

    value(0,40,50,d->temp,1); label(42,53,"*C");
    value(58,108,50,d->hpa,1); label(110,53,"hPa");
}
