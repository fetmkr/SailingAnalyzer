#include "stats.h"
#include <cassert>
#include <cstdio>
#include <algorithm>
#include <vector>
#include <random>
using namespace rx18;
static rf::Frame packet(unsigned seq,uint8_t boat=1,bool fix=true){
    rf::Frame f{rf::Done,13,211,-23,{}};
    race_fix_t p=race_make(boat,seq,fix?37.1:NAN,127.2,1.2,90);
    assert(race_pack(f.data,&p));
    return f;
}
int main(){
    Stats s{};
    unsigned n=0;
    assert(!s.rate(15,1,n));
    assert(isnan(s.instant.dbm(95)));
    std::mt19937 rand(18);
    std::vector<int> values;
    for(int k=0;k<50000;++k){auto raw=rand()%256; s.observe(raw); values.push_back(raw);}
    std::sort(values.rbegin(),values.rend());
    for(unsigned p=1;p<=100;++p) assert(s.instant.quantile(p)==values[(values.size()*p+99)/100-1]);
    assert(s.rate(15,10,n) && n==0);
    assert(s.accept(packet(7),0,0).kind==Good);
    assert(s.accept(packet(0,1,false),1000,0).kind==NoFix);
    assert(s.field==2 && s.noFix==1 && s.gapMin==0 && !s.uncertain);
    auto f=packet(2);
    f.data[0]|=128;
    assert(s.accept(f,3000,0).simulated && s.gapMin==1 && s.sim==1);
    s.accept(f,11000,0); s.accept(packet(3),19000,0);
    assert(s.uncertain==2 && s.gapMin==1);
    assert(s.accept(packet(5,2),20000,0).kind==Other);
    f.irq=rf::Pre|rf::Done|rf::Crc;
    assert(s.accept(f,22000,0).kind==CRC && s.crc==1 && s.pre==1);
    f.irq=rf::Header;
    assert(s.accept(f,22001,0).kind==BadHeader);
    f.irq=rf::Timeout;
    assert(s.accept(f,22002,0).kind==TimedOut);
    f.irq=rf::Pre;
    assert(s.accept(f,22003,0).kind==None);
    f.irq=rf::Done;
    memcpy(f.data,payload17,sizeof f.data);
    assert(s.accept(f,23000,0).kind==Bench);
    f.data[7]^=1;
    assert(s.accept(f,23100,0).kind==BadFormat);
    f.len=12;
    assert(s.accept(f,23200,0).kind==WrongLen);
    assert(s.field==5 && s.bench==1 && s.packet.count==6 && s.activity());
    assert(!s.rate(15,4,n) && !s.rate(15,0,n) && !s.rate(16,5,n));
    assert(s.rate(15,7,n) && n==5 && s.rate(17,1000,n) && n==1);
    Plan p{};
    assert(plan("start",1100,p) && !strcmp(p.kinds,"Q"));
    assert(plan("compare",60,p) && !strcmp(p.kinds,"QGCQ"));
    assert(plan("bletest",60,p) && !strcmp(p.kinds,"QBQ"));
    assert(!plan("bletest",61,p) && !plan("compare",301,p) && !plan("start",0,p) && !plan("start",3601,p) && !plan("tx",5,p));
    puts("ok: RSSI 100 ranks over 50000 samples, packet rejection, no-fix, ID, sequence wraps, 17 signature, TxDone rate, plans");
}
