#include "../main/control.h"
#include <cassert>
#include <cstdio>
using namespace bench;
static Request read(const char *text) {
    Console c;
    for (; *text; ++text) assert(c.feed(*text).action == Action::None);
    return c.feed('\r');
}
static int check(Request cmd, int count, bool trace) {
    Program run;
    assert(!run.on && !run.running());
    int t = 0;
    assert(run.start(cmd, t));
    assert(!run.start({Action::Sweep}, t));
    for (int i=0; i<count; ++i) {
        assert(run.running() && !run.on && run.deadline == t);
        auto p=run.next();
        if (trace) printf("%d %d %d\n",t,p.dbm,p.on_ms);
        if (cmd.action == Action::Sweep) {
            assert(p.dbm == levels[(i/5)%7]);
            assert(p.round == 1+i/35 && p.sample == 1+i%5);
            assert(p.on_ms == 60+20*((i/5)%7));
            if (i%5==0) assert(t == (i/5)*3000);
        }
        run.began(t);
        assert(run.on && run.deadline == t+p.on_ms);
        t+=p.on_ms;
        run.ended(t);
        assert(!run.on);
        if (i+1<count) t+=p.gap_ms;
    }
    assert(!run.running());
    return t;
}

int main(int argc,char **argv) {
    if (argc>1) {
        bool sweep=!strcmp(argv[1],"sweep");
        check(read(argv[1]),sweep ? 105:5,true);
        return 0;
    }
    assert(read("test").dbm==8 && read("test").action==Action::Test);
    assert(read("test 12").dbm==12 && read("test 0").dbm==0);
    assert(read("stop").action==Action::Stop && read("status").action==Action::Status);
    const char *bad[]={"test -1","sweep 2","tx","cw","cw 23 500","cw 16","test 13","test 8 y",
        "cw 8 0","cw 8 3001","cw 8 99999999999999999","cw 8 200.5","cw 3 300",
        "cw 8 200 12","                                            test 20"};
    for (auto cmd: bad) assert(read(cmd).action==Action::Invalid);
    Console c;
    c.feed('t'); c.feed('e');
    assert(c.feed('!').action==Action::Stop);
    assert(c.feed('\n').action==Action::None);
    assert(!Program{}.start({Action::Tone,22,0},0));
    assert(check(read("test"),5,false)==3000);
    assert(check(read("sweep"),105,false)==61000);
    assert(check(read("cw 22 3000"),1,false)==3000);
    Program run;
    run.start(read("sweep"),0); run.began(0); run.cancel();
    assert(!run.running() && !run.on);
    run.start(read("sweep"),0); run.began(0); run.ended(60); run.cancel();
    assert(!run.running() && !run.on);
    Buttons b;
    auto push=[&](int t, bool down){return b.poll(t,down,false,false).action;};
    assert(push(0,true)==Action::None && push(3000,true)==Action::None);
    assert(push(3100,false)==Action::None && push(3200,false)==Action::None);
    push(3300,true); push(3320,false); assert(push(3390,false)==Action::None);
    push(3400,true); push(3450,true); push(3500,false); assert(push(3530,false)==Action::Test);
    push(3800,true); push(3850,true); push(5300,false); assert(push(5350,false)==Action::Sweep);
    assert(b.poll(5400,true,true,true).action==Action::Stop);
    push(5600,true); push(5700,false); assert(push(5800,false)==Action::None);
    puts("PASS commands, malformed input, test, sweep, CW timeout schedule, cancellation and optional keys");
}
