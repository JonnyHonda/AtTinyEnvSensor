// Optional GY-21 (HTU21D, SHT21 or Si7021) wired to the receiver itself.
#pragma once

#include <stdint.h>

void roomSensorBegin();

// Call from loop(). Never waits for a measurement, so packets aren't missed.
// Returns true when there is a new reading; false if there is none yet or no
// sensor is fitted.
bool roomSensorPoll(int16_t &tempC100, uint16_t &rhC100);
