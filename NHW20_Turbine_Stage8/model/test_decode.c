#include "decode.h"
#include <assert.h>
#include <stdio.h>
int main(void)
{
    /* Synthetic bytes, not captured vehicle frames. Never transmit them. */
    Nhw20PowerRequest p;
    Nhw20SpeedRequest s;
    Nhw20EngineFeedback f;
    const uint8_t a[7]={0xFC,160,0,0,0,0,0};
    const uint8_t b[6]={0,0x6A,130,0xFC,115,0};
    const uint8_t c[5]={0x55,130,100,0x7F,0};
    assert(nhw20_decode_038(a,sizeof a,&p));
    assert(p.power_raw==160 && p.requested_carrier_w==40000);
    assert(nhw20_decode_348(b,sizeof b,&s));
    assert(s.engine_state_raw==3 && s.requested_carrier_rpm==3250
           && s.estimated_engine_torque_nm==115);
    assert(nhw20_decode_3c8(c,sizeof c,&f));
    assert(f.status_raw==0x55 && f.ecm_requested_carrier_rpm==3250
           && f.reported_carrier_rpm==3200 && f.auxiliary_raw==0x7F);
    assert(!nhw20_decode_038(a,6,&p));
    assert(!nhw20_decode_348(b,5,&s));
    assert(!nhw20_decode_3c8(c,4,&f));
    assert(!nhw20_decode_038(NULL,7,&p));
    assert(!nhw20_decode_348(b,6,NULL));
    unsigned cases=0;
    for (unsigned raw=0;raw<1024;raw++) {
        for (unsigned high=0;high<64;high++) {
            uint8_t x[7]={(uint8_t)((high<<2)|(raw>>8)),(uint8_t)raw,0,0,0,0,0};
            assert(nhw20_decode_038(x,7,&p));
            assert(p.power_raw==raw && p.requested_carrier_w==raw*250);
            uint8_t y[6]={0,0,0,x[0],x[1],0};
            assert(nhw20_decode_348(y,6,&s));
            assert(s.estimated_engine_torque_nm==(raw>=512?(int)raw-1024:(int)raw));
            ++cases;
        }
    }
    printf("PASS: fixed vectors and %u bit-field cases\n",cases);
}
