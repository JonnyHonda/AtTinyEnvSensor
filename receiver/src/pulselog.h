// Pulse log: a diagnostic build mode (PULSE_LOG) that prints a summary of
// every burst seen on the receive pin, so a signal that arrives but won't
// decode can be told apart from no signal at all.
#pragma once

#include <stdint.h>

// Every pulse taken from the edge ring, in order.
void pulseLogPulse(uint8_t level, uint32_t durationUs);
// A packet with a valid CRC was decoded from the current burst.
void pulseLogDecoded();
// Call after draining the ring: idleUs is the time since the last edge,
// dropped the running count of pulses lost to a full ring.
void pulseLogPoll(uint32_t idleUs, uint32_t dropped);
