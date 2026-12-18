#include <assert.h>
#include <stdio.h>
#include "c39_led_sleep.h"
static uint8_t regs[8];static int step,fail,stale;
static int rd(void *u,uint8_t r,uint8_t *v){(void)u;assert(r==3||r==7);if(++step==fail)return -1;*v=regs[r];return 0;}
static int wr(void *u,uint8_t r,uint8_t v){(void)u;if(++step==fail)return -1;assert((r==3&&step==2)||(r==7&&step==4));if(!stale)regs[r]=v;return 0;}
int main(void){
 c39_tca_bus b={0,rd,wr};unsigned count=0;
 for(int a=0;a<256;a++)for(int c=0;c<256;c++)for(int v=0;v<2;v++){
  regs[3]=a;regs[7]=c;step=0;
  assert(c39_led_power(&b,v));assert(regs[3]==((a&127)|(v<<7)));assert(regs[7]==(c&127));count++;
 }
 for(fail=1;fail<=6;fail++){regs[3]=regs[7]=255;step=0;assert(!c39_led_power(&b,0));}
 fail=0;step=0;stale=1;regs[3]=255;regs[7]=0;assert(!c39_led_power(&b,0));
 printf("PASS P17 register logic: %u combinations, 6 injected I/O failures and stale readback. Mock bus, no physical board or ESP-IDF build.\n",count);
}
