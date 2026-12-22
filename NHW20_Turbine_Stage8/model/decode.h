#ifndef NHW20_DECODE_H
#define NHW20_DECODE_H
#include <stddef.h>
#include <stdint.h>
#include <stdbool.h>

/* Passive offline frame interpretation. No CAN driver or frame encoder.
   Units follow V29 instruction dataflow, torque/power cross-checks and RM1076E.
   State values 0..3 observed; 4..7 preserved as raw unknown state. */
typedef struct {
    uint16_t power_raw;              /* 0.25 kW/count */
    uint32_t requested_carrier_w;
} Nhw20PowerRequest;

typedef struct {
    uint8_t engine_state_raw;
    uint16_t requested_carrier_rpm;
    int16_t estimated_engine_torque_nm; /* signed 10-bit field, 1 Nm/count */
} Nhw20SpeedRequest;

typedef struct {
    uint8_t status_raw;
    uint16_t ecm_requested_carrier_rpm; /* 25 RPM/count */
    uint16_t reported_carrier_rpm;      /* 32 RPM/count */
    uint8_t auxiliary_raw;
} Nhw20EngineFeedback;

bool nhw20_decode_038(const uint8_t *bytes, size_t count, Nhw20PowerRequest *out);
bool nhw20_decode_348(const uint8_t *bytes, size_t count, Nhw20SpeedRequest *out);
bool nhw20_decode_3c8(const uint8_t *bytes, size_t count, Nhw20EngineFeedback *out);
#endif
