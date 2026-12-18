#include <assert.h>
#include <stdio.h>
#include "c40_leds.h"
static int step, fail, stale;
static uint8_t regs[8];
static int rd(void *p, uint8_t r, uint8_t *v) {
    (void)p; assert(r==2||r==6); if (++step==fail) return -1;
    *v=regs[r]; return 0;
}
static int wr(void *p, uint8_t r, uint8_t v) {
    (void)p; assert(r==2||r==6); if (++step==fail) return -1;
    if (!stale) regs[r]=v;
    return 0;
}
int main(void) {
    c40_tca_bus b={0,rd,wr};
    unsigned n=0;
    for(int i=0;i<256;i++) for(int j=0;j<256;j++) for(int m=0;m<8;m++) {
        regs[2]=i;regs[6]=j;step=0;
        assert(c40_links(&b,m));
        assert(regs[2]==((i&248)|m) && regs[6]==(j&248));n++;
    }
    for(fail=1;fail<=6;fail++){
        regs[2]=regs[6]=255;step=0;assert(!c40_links(&b,0));
    }
    fail=0;stale=1;step=0;regs[2]=regs[6]=255;
    assert(!c40_links(&b,0));assert(regs[6]==255);
    assert(!c40_links(&b,8));assert(!c40_links(NULL,1));
    printf("PASS U15 port 0, %u latch/config/LED combinations and 6 I/O faults, stale write check. Mock only, ESP target not compiled.\n",n);
}
