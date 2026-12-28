#pragma once
#include <stdbool.h>
#include <stdint.h>

typedef struct {
    uint32_t frames, extended, last_id, last_tick, errors;
    bool seen;
} can_rx_t;

// Count 29-bit data frames separately. A standard CAN ID or a remote request
// cannot establish receipt of a marine data frame. Do not log payloads.
static inline void can_count(can_rx_t *rx, uint32_t now, uint32_t id, bool ide, bool rtr)
{
    ++rx->frames;
    if (!ide || rtr) return;
    ++rx->extended;
    rx->seen = true;
    rx->last_id = id;
    rx->last_tick = now;
}

static inline const char *can_state(const can_rx_t *rx, uint32_t now, uint32_t timeout)
{
    if (!rx->seen) return rx->frames ? "NO_EXT_DATA" : "WAIT";
    return now - rx->last_tick <= timeout ? "RX" : "STALE";
}

// PDU1 uses PS for the destination. PDU2 uses it as the PGN low byte.
static inline uint32_t can_pgn(uint32_t id)
{
    uint32_t pgn = (id >> 8) & 0x3ffffu;
    return ((pgn >> 8) & 0xff) < 240 ? (pgn & ~0xffu) : pgn;
}
