#pragma once
#include <stdint.h>
#include <stdbool.h>
#include <stdatomic.h>
#include <string.h>
#include "race_file.h"

// One producer and one consumer. The consumer reads ahead, but the producer
// may reuse space only after the corresponding SD sync has succeeded.
// Positions are monotonic uint32 byte offsets, capacity is a power of two.
typedef struct {
    uint8_t *bytes;
    uint32_t size;
    atomic_uint head,tail;
} race_ring_t;
static inline bool ring_init(race_ring_t *q,uint8_t *bytes,unsigned n)
{
    if(!bytes || n<sizeof(race_row_t) || (n&(n-1))) return false;
    q->bytes=bytes;
    q->size=n;
    atomic_init(&q->head,0);
    atomic_init(&q->tail,0);
    return true;
}
static inline unsigned ring_length(uint8_t tag)
{
    // 0xa2 exists only inside this ring. Restore the original NAV tag
    // before the writer sees the row, preserving its checksum and size.
    if(tag==0xa2) return sizeof(race_row_t);
    return tag==0xa1 ? offsetof(race_row_t,env) : IMU_SIZE;
}
static inline unsigned ring_used(const race_ring_t *q)
{
    unsigned t=atomic_load_explicit(&q->tail,memory_order_acquire);
    return atomic_load_explicit(&q->head,memory_order_acquire)-t;
}
static inline bool ring_push(race_ring_t *q,const race_row_t *r)
{
    unsigned h=atomic_load_explicit(&q->head,memory_order_relaxed);
    uint8_t tag=r->bytes[0]==0xa1 && r->env.due ? 0xa2 : r->bytes[0];
    unsigned n=ring_length(tag);
    if(h-atomic_load_explicit(&q->tail,memory_order_acquire)>q->size-n) return false;
    unsigned i=h&(q->size-1), first=q->size-i<n?q->size-i:n;
    memcpy(q->bytes+i,r,first);
    if(n>first) memcpy(q->bytes,(const uint8_t*)r+first,n-first);
    q->bytes[i]=tag;
    atomic_store_explicit(&q->head,h+n,memory_order_release);
    return true;
}
static inline bool ring_read(const race_ring_t *q,unsigned *cursor,race_row_t *r)
{
    if(*cursor==atomic_load_explicit(&q->head,memory_order_acquire)) return false;
    unsigned i=*cursor&(q->size-1),n=ring_length(q->bytes[i]);
    unsigned first=q->size-i<n?q->size-i:n;
    *r=(race_row_t){0};
    memcpy(r,q->bytes+i,first);
    if(n>first) memcpy((uint8_t*)r+first,q->bytes,n-first);
    if(r->bytes[0]==0xa2) r->bytes[0]=0xa1;
    *cursor+=n;
    return true;
}
static inline void ring_commit(race_ring_t *q,unsigned cursor)
{
    atomic_store_explicit(&q->tail,cursor,memory_order_release);
}
