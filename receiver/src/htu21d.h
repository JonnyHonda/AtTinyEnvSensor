// Raw value checks and conversions for the HTU21D, SHT21 and Si7021.
// No Arduino dependencies, so it can be unit-tested on a PC.
#pragma once

#include <stdint.h>
#include "protocol.h"

// Checks the three bytes of one measurement (value, value, CRC). All zeros has
// a valid CRC but only comes from a data line stuck low, so it is rejected.
inline bool htu21dRaw(const uint8_t buf[3], uint16_t &raw)
{
    if (crc8_seed(0x00, buf, 2) != buf[2])
        return false;
    raw = ((uint16_t)buf[0] << 8 | buf[1]) & 0xFFFC;    // low two bits are status
    return raw != 0;
}

inline int16_t htu21dTemperature(uint16_t raw)          // centi-degC
{
    return (int16_t)(((int32_t)17572 * raw) >> 16) - 4685;
}

inline uint16_t htu21dHumidity(uint16_t raw)            // centi-%RH
{
    int32_t rh = (((int32_t)12500 * raw) >> 16) - 600;
    return rh < 0 ? 0 : rh > 10000 ? 10000 : (uint16_t)rh;
}
