#ifdef PULSE_LOG

#include <Arduino.h>

#include "pulselog.h"
#include "protocol.h"

constexpr uint32_t T = PROTO_HALF_BIT_US;
// No edge for this long ends a burst. Longer than the gap between repeats,
// so a node's three frames are summarised together.
constexpr uint32_t BURST_END_US = 100000;
// A pulse this long inside a burst is the gap between repeats, not a fault.
constexpr uint32_t REPEAT_GAP_US = 5000;
constexpr uint8_t SAMPLE_LEN = 40;

struct Burst {
    bool active;
    uint32_t leadUs;            // idle time before the burst
    uint8_t leadLevel;
    uint32_t pulses;
    uint32_t tooShort;          // < T/2: the decoder resets
    uint32_t one;               // one half-bit
    uint32_t two;               // two half-bits
    uint32_t tooLong;           // > 5T/2 but not a repeat gap: the decoder resets
    uint32_t gaps;
    uint32_t minUs[2], maxUs[2];    // by level, 0 = low, 1 = high
    uint32_t decoded;
    uint32_t droppedAtStart;
    uint8_t sampleLen;
    uint16_t sampleUs[SAMPLE_LEN];
    uint8_t sampleLevel[SAMPLE_LEN];
};

static Burst b;
static uint32_t lastDropped = 0;

void pulseLogPulse(uint8_t level, uint32_t durationUs)
{
    level = level ? 1 : 0;
    if (!b.active) {
        // The first pulse to end is the idle level before the burst.
        b = {};
        b.active = true;
        b.leadUs = durationUs;
        b.leadLevel = level;
        b.minUs[0] = b.minUs[1] = UINT32_MAX;
        b.droppedAtStart = lastDropped;
        return;
    }

    b.pulses++;
    if (durationUs >= REPEAT_GAP_US) {
        b.gaps++;
        return;
    }
    if (durationUs < T / 2)
        b.tooShort++;
    else if (durationUs < T * 3 / 2)
        b.one++;
    else if (durationUs <= T * 5 / 2)
        b.two++;
    else
        b.tooLong++;

    if (durationUs < b.minUs[level])
        b.minUs[level] = durationUs;
    if (durationUs > b.maxUs[level])
        b.maxUs[level] = durationUs;

    if (b.sampleLen < SAMPLE_LEN) {
        b.sampleUs[b.sampleLen] = durationUs > 65535 ? 65535 : durationUs;
        b.sampleLevel[b.sampleLen] = level;
        b.sampleLen++;
    }
}

void pulseLogDecoded()
{
    b.decoded++;
}

static void printRange(const char *name, uint8_t level)
{
    if (b.minUs[level] == UINT32_MAX)
        Serial.printf("%s none", name);
    else
        Serial.printf("%s %lu-%lu us", name, (unsigned long)b.minUs[level],
                      (unsigned long)b.maxUs[level]);
}

void pulseLogPoll(uint32_t idleUs, uint32_t dropped)
{
    if (!b.active || idleUs < BURST_END_US) {
        lastDropped = dropped;
        return;
    }
    b.active = false;

    Serial.printf("burst: %lu pulses after %lu ms idle %s, ",
                  (unsigned long)b.pulses, (unsigned long)(b.leadUs / 1000),
                  b.leadLevel ? "HIGH" : "low");
    printRange("high", 1);
    Serial.print(", ");
    printRange("low", 0);
    Serial.printf("\n  1T %lu, 2T %lu, too short %lu, too long %lu, repeat gaps %lu, "
                  "decoded %lu, dropped %lu\n",
                  (unsigned long)b.one, (unsigned long)b.two,
                  (unsigned long)b.tooShort, (unsigned long)b.tooLong,
                  (unsigned long)b.gaps, (unsigned long)b.decoded,
                  (unsigned long)(dropped - b.droppedAtStart));
    Serial.print("  first:");
    for (uint8_t i = 0; i < b.sampleLen; i++)
        Serial.printf(" %c%u", b.sampleLevel[i] ? 'H' : 'L', b.sampleUs[i]);
    Serial.println();
    lastDropped = dropped;
}

#endif
