#pragma once
#include <stdbool.h>
#include <stdint.h>

enum { SD_VERSION=1, SD_BYTES=16, SD_CMD_BYTES=3 };
enum sd_phase {
    SD_CHECKING, SD_READY, SD_STARTING, SD_ACTIVE, SD_STOPPING, SD_CLOSED,
    SD_NO_CARD, SD_OPEN_ERROR, SD_WRITE_ERROR, SD_STALLED
};
enum sd_command { SD_START=1, SD_STOP, SD_RECHECK };

typedef struct {
    void (*snapshot)(uint8_t status[SD_BYTES]);
    bool (*request)(const uint8_t cmd[SD_CMD_BYTES]);
} sd_link_t;

static inline bool sd_allowed(unsigned phase, unsigned op)
{
    if (op==SD_START) return phase==SD_READY || phase==SD_CLOSED;
    if (op==SD_STOP) return phase==SD_ACTIVE || phase==SD_STALLED || phase==SD_STARTING;
    return op==SD_RECHECK && (phase==SD_NO_CARD || phase==SD_OPEN_ERROR || phase==SD_WRITE_ERROR);
}

static inline bool sd_valid_command(unsigned phase, uint8_t revision, const uint8_t *cmd)
{
    return cmd[0]==SD_VERSION && cmd[2]==revision && sd_allowed(phase,cmd[1]);
}

static inline void sd_status(uint8_t *out, uint8_t phase, uint8_t revision,
                             uint32_t nav, uint32_t imu, uint32_t drops)
{
    out[0]=SD_VERSION; out[1]=phase; out[2]=revision; out[3]=0;
    for(unsigned i=0;i<4;i++) {
        out[4+i]=(uint8_t)(nav>>(8*i));
        out[8+i]=(uint8_t)(imu>>(8*i));
        out[12+i]=(uint8_t)(drops>>(8*i));
    }
}
