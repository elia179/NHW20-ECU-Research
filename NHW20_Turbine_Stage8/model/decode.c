#include "decode.h"

/* In V29, helper 0xEB6A stores the low ten bits into a big-endian
   16-bit window while preserving the upper six bits. */
static uint16_t low10be(const uint8_t *b)
{
    return (uint16_t)(((uint16_t)(b[0] & 3u) << 8) | b[1]);
}
static int16_t signed10(uint16_t raw)
{
    return (int16_t)(raw >= 512u ? (int)raw - 1024 : (int)raw);
}

bool nhw20_decode_038(const uint8_t *b, size_t n, Nhw20PowerRequest *out)
{
    if (!b || !out || n != 7) return false;
    uint16_t raw = low10be(b);
    *out = (Nhw20PowerRequest){raw, (uint32_t)raw * 250u};
    return true;
}
bool nhw20_decode_348(const uint8_t *b, size_t n, Nhw20SpeedRequest *out)
{
    if (!b || !out || n != 6) return false;
    *out = (Nhw20SpeedRequest){(uint8_t)(b[1] >> 5),
                              (uint16_t)b[2] * 25u, signed10(low10be(b+3))};
    return true;
}
bool nhw20_decode_3c8(const uint8_t *b, size_t n, Nhw20EngineFeedback *out)
{
    if (!b || !out || n != 5) return false;
    *out = (Nhw20EngineFeedback){b[0],(uint16_t)b[1]*25u,
                                 (uint16_t)b[2]*32u,b[3]};
    return true;
}
