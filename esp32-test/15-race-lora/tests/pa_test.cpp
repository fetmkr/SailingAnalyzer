#include "race_pa.h"
#include "field_power.h"
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <initializer_list>
#include <cassert>
struct Trace:RadioLibHal {
 unsigned char reg[65536]={}; long t=0;
 bool drop=false; unsigned steps=0; uint8_t duty=0,hp=0,param=0;
 Trace():RadioLibHal(1,2,0,1,1,2) {
   reg[0x8e7]=0x18; reg[0x8d8]=0xC8;
   memcpy(reg+0x320,"SX1261",6);
 }
 void pinMode(uint32_t,uint32_t) override {}
 void digitalWrite(uint32_t,uint32_t) override {}
 uint32_t digitalRead(uint32_t) override {return 0;}
 void attachInterrupt(uint32_t,void(*)(),uint32_t) override {}
 void detachInterrupt(uint32_t) override {}
 void delay(RadioLibTime_t ms) override { t+=1000*ms; }
 void delayMicroseconds(RadioLibTime_t us) override { t+=us; }
 RadioLibTime_t millis() override { return (++t)/1000; }
 RadioLibTime_t micros() override { return ++t; }
 long pulseIn(uint32_t,uint32_t,RadioLibTime_t) override {return 0;}
 void spiBegin() override {}
 void spiEnd() override {}
 void spiBeginTransaction() override {}
 void spiEndTransaction() override {}
 void spiTransfer(uint8_t *out,size_t n,uint8_t *in) override {
   memset(in,0,n); if(n>=2)in[1]=0x24;
   const auto op=out[0];
   const unsigned addr=n>=3?out[1]*256+out[2]:0;
   if(op==0x1d && n>=5) memcpy(in+4,reg+addr,n-4);
   if(op==0x0d && n>=4) {
     if(drop && addr==0x8e7) in[1]=0x2a;
     else memcpy(reg+addr,out+3,n-3);
   }
   if(op==0x95 && n==5) {
     assert(out[3]==0 && out[4]==1);
     reg[0x8e7]=drop ? 0x18:0x38;
     duty=out[1];hp=out[2]; steps=1;
   }
   if(op==0x8e){assert(steps==1 && out[2]==4);param=out[1];steps=2;}
   if(op==0x0d && addr==0x8e7 && steps==2){assert(out[3]==0x38);steps=3;}
   if(op==0x1d && addr==0x8e7 && steps==3)steps=4;
   if(op==0x11 && n>=3) in[2]=0x01;
   if(op==0xc0 && n>=3) in[2]=0x24;

 }
};
int main(){
 Trace bus; Module mod(&bus,7,47,8,48); RaceRadio rf(&mod);
 assert(!rf.begin(922.5f,250.0f,7,7,0x12,8,10,1.8f));
 assert(bus.steps==4 && bus.duty==3 && bus.hp==1 && bus.param==20 && !rf.checkBeforeTx());
 unsigned tested=0;
 for(int p=0;p<=127;++p){
   bus.steps=0;
   if(!power_allowed(1,TX_LORA,p,20)){
     assert(rf.setOutputPower(p)!=0 && !bus.steps);
     continue;
   }
   assert(!rf.setOutputPower(p));
   assert(bus.steps==4 && !rf.checkBeforeTx() && rf.last_ocp==0x38);
   printf("%d,%d,%d,%d,%02X\n",p,bus.duty,bus.hp,bus.param,rf.last_ocp);
   ++tested;
 }
 assert(tested==9 && rf.setOutputPower(-1)!=0);
 bus.reg[0x08e7]=0x18;
 assert(rf.checkBeforeTx()==RaceRadio::ocp_error);
 bus.drop=true;
 assert(rf.setOutputPower(22)!=0 && rf.checkBeforeTx()!=0);
 bus.drop=false;
 assert(!rf.setOutputPower(8) && !rf.checkBeforeTx() && rf.last_ocp==0x38);
}
