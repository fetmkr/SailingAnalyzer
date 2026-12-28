// cc -std=c11 -I../common/bringup tests/heading_test.c ../common/bringup/screen.c -lm -o /tmp/heading_test && /tmp/heading_test
#include "heading.h"
#include <assert.h>
#include <stdio.h>

static void set_word(uint8_t *dest, int value)
{
    dest[0] = (uint8_t)value;
    dest[1] = (uint16_t)value >> 8;
}

int main(void)
{
    display_data_t d = {0};
    uint8_t fb[1024];
    uint8_t rv[14] = {5,0,3};
    set_word(rv+12,143); // 2 degrees in radians, Q12
    // Pitch around the installed upright pose, facing magnetic north.
    // A valid rotation vector must suffice without a magnetic-field report.
    for (int pitch=-20; pitch<=20; ++pitch) {
        float a = (90+pitch)*3.14159265f/360;
        set_word(rv+4,lroundf(16384*sinf(a)));
        set_word(rv+10,lroundf(16384*cosf(a)));
        for (int status=0; status<=3; ++status) {
            rv[2]=0xf0 | status;
            heading_report(&d,rv);
            assert(d.accuracy==status && fabsf(d.heading_error_deg-2)<0.02f);
            assert(fabsf(d.pitch-pitch)<0.02f && fabsf(d.heel)<0.02f);
            if (status<2) assert(isnan(d.hdg));
            else assert(fabsf(d.hdg)<0.02f);
        }
    }
    render_screen(fb,&d);
    assert(!fb[36]);
    set_word(rv+12,858); // 12 degrees, keep digits and add warning glyph
    heading_report(&d,rv);
    render_screen(fb,&d);
    assert(isfinite(d.hdg) && fb[36]);
    heading_expire(&d);
    assert(isnan(d.hdg) && isnan(d.heel) && isnan(d.pitch) && isnan(d.heading_error_deg));
    set_word(rv+12,65535);
    heading_report(&d,rv);
    assert(isnan(d.hdg));
    set_word(rv+12,143);
    set_word(rv+4,0);
    set_word(rv+10,16384);
    heading_report(&d,rv);
    assert(isnan(d.hdg) && isnan(d.heel) && fabsf(d.pitch+90)<0.02f);
    set_word(rv+10,0);
    heading_report(&d,rv);
    assert(isnan(d.hdg) && isnan(d.pitch) && d.accuracy==0);
    puts("PASS heading status, pitch, Q12 error, OLED warning, expiry, vertical bow, invalid quaternion");
}
