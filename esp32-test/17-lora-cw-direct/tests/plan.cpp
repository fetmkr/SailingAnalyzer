#include "../main/plan.h"
#include <cassert>
#include <cstdio>
#include <initializer_list>
using namespace bench;
int main(){
    for(auto plan:{Plan::Eight,Plan::Compare}){
        int observed[2][23][4]={};
        int dur=0;
        for(int i=0;i<count(plan);i++){
            const auto p=pulse(plan,i);
            int k=p.profile-'A';
            assert(k>=0 && k<4 && p.requested<=22 && p.pa.hp<=7 && p.pa.duty<=4 && p.pa.tx<=22);
            assert((k==0&&p.ocp==24)||(k>0&&p.ocp==56));
            if(k==2)assert(p.pa.hp==7&&p.pa.duty==4&&p.pa.tx==p.requested);
            if(k==3)assert(p.requested==8&&p.pa.hp==1&&p.pa.duty==2&&p.pa.tx==22);
            if(k<2 && p.requested==8)assert(p.pa.hp==2&&p.pa.duty==4&&p.pa.tx==13);
            observed[p.packet][p.requested][k]++;
            dur+=quietMs+(p.packet?packetDeadlineMs:cwMs);
        }
        for(auto p:powers) for(int k=0;k<4;k++) {
            assert(observed[1][p][k]==(p==8?rounds:0));
            assert(observed[0][p][k]==((p==8||(plan==Plan::Compare&&k<3))?rounds:0));
        }
        assert(dur<20000);
        printf("PASS %d pulses, %d ms budget before command overhead\n",count(plan),dur);
    }
}
