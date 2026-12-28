#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "can_rx.h"

int main(void)
{
    can_rx_t rx = {0};
    assert(!strcmp(can_state(&rx,0,3000), "WAIT"));
    can_count(&rx,10,0x123,false,false);
    can_count(&rx,20,0x19F11201,true,true);
    assert(!strcmp(can_state(&rx,30,3000),"NO_EXT_DATA"));
    assert(rx.frames==2 && !rx.seen && !rx.extended);
    can_count(&rx,100,0x19F11201,true,false);
    assert(rx.seen && rx.extended==1 && rx.frames==3);
    assert(can_pgn(rx.last_id)==127250);
    assert(can_pgn(0x18EAFF34)==59904);
    assert(can_pgn(0x18EA2034)==59904);
    assert(can_pgn(0x19EFFF34)==0x1ef00);
    assert(can_pgn(0x19F0FF34)==0x1f0ff);
    assert(!strcmp(can_state(&rx,3100,3000),"RX"));
    can_count(&rx,3101,0x7ff,false,false);
    assert(!strcmp(can_state(&rx,3101,3000),"STALE"));
    can_count(&rx,UINT32_MAX-5,0x09F80210,true,false);
    assert(!strcmp(can_state(&rx,8,3000),"RX"));
    assert(can_pgn(rx.last_id)==129026 && rx.extended==2);
    puts("PASS CAN ID types, PGN, freshness, recovery and tick rollover");
}
