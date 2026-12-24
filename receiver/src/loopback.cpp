#ifdef LOOPBACK_TEST

#include <Arduino.h>

#include "loopback.h"
#include "protocol.h"

constexpr uint8_t TX_PIN = 5;
constexpr uint8_t NODE_ID = 250;
constexpr uint32_t INTERVAL_MS = 30000;

constexpr uint16_t FRAME_HALVES = ((PROTO_PREAMBLE_LEN + 1 + PROTO_MAX_PACKET_LEN) * 8 + 1) * 2;
constexpr uint16_t GAP_HALVES = PROTO_REPEAT_GAP_MS * 1000 / PROTO_HALF_BIT_US;
constexpr uint16_t MAX_HALVES = PROTO_REPEATS * (FRAME_HALVES + GAP_HALVES);

// The whole burst is pre-encoded as half-bit levels and clocked out by the RMT
// peripheral. A software timer isn't steady enough: with WiFi on it stalls for
// milliseconds at a time, which corrupts every repeat.
static uint8_t halves[MAX_HALVES];
static rmt_data_t symbols[MAX_HALVES / 2];    // two half-bits each
static uint8_t seq = 0;
static uint32_t lastSendMs;

static void pushBit(uint16_t &n, uint8_t bit)
{
    halves[n++] = bit;
    halves[n++] = !bit;
}

static void pushByte(uint16_t &n, uint8_t byte)
{
    for (uint8_t m = 0x80; m; m >>= 1)
        pushBit(n, (byte & m) ? 1 : 0);
}

static void sendPacket()
{
    // Every reading type, so the whole receiver path gets exercised. The
    // temperature is a sawtooth 20.00 -> 21.90 C and the wind turns 22.5
    // degrees a packet, so successive readings are visibly different.
    int16_t temp = 2000 + (seq % 20) * 10;
    static uint16_t rainTips = 0;
    rainTips += seq % 3;

    uint8_t pkt[PROTO_MAX_PACKET_LEN];
    uint8_t len = proto_begin(pkt, NODE_ID, seq, 3000);
    len = proto_put16(pkt, len, PROTO_TEMPERATURE, (uint16_t)temp);
    len = proto_put16(pkt, len, PROTO_HUMIDITY, 5000);
    len = proto_put16(pkt, len, PROTO_PRESSURE, 10132);
    len = proto_put16(pkt, len, PROTO_WIND_SPEED, 350);
    len = proto_put16(pkt, len, PROTO_WIND_GUST, 720);
    len = proto_put16(pkt, len, PROTO_WIND_DIRECTION, (seq % 16) * 225);
    len = proto_put32(pkt, len, PROTO_RAIN, ((uint32_t)rainTips << 16) | 279);
    len = proto_end(pkt, len);

    uint16_t n = 0;
    for (uint8_t r = 0; r < PROTO_REPEATS; r++) {
        for (uint8_t i = 0; i < PROTO_PREAMBLE_LEN; i++)
            pushByte(n, PROTO_PREAMBLE_BYTE);
        pushByte(n, PROTO_SYNC_BYTE);
        for (uint8_t i = 0; i < len; i++)
            pushByte(n, pkt[i]);
        pushBit(n, 0);
        for (uint16_t i = 0; i < GAP_HALVES; i++)
            halves[n++] = 0;
    }

    for (uint16_t i = 0; i < n; i += 2) {
        rmt_data_t &s = symbols[i / 2];
        s.duration0 = PROTO_HALF_BIT_US;
        s.level0 = halves[i];
        s.duration1 = PROTO_HALF_BIT_US;
        s.level1 = halves[i + 1];
    }
    if (!rmtWriteAsync(TX_PIN, symbols, n / 2)) {
        Serial.println("loopback: send failed");
        return;
    }
    Serial.printf("loopback: sent node %u seq %u (%u bytes): %.2f C, rain tips %u\n",
                  NODE_ID, seq, len, temp / 100.0, rainTips);
    seq++;
}

void loopbackBegin()
{
    // 1 MHz: durations are in microseconds.
    if (!rmtInit(TX_PIN, RMT_TX_MODE, RMT_MEM_NUM_BLOCKS_1, 1000000))
        Serial.println("loopback: RMT init failed");

    lastSendMs = millis() - INTERVAL_MS + 5000;     // first packet after ~5 s
    Serial.println("LOOPBACK TEST MODE: jumper GPIO5 -> GPIO4");
}

void loopbackLoop()
{
    if (millis() - lastSendMs < INTERVAL_MS)
        return;
    lastSendMs = millis();
    sendPacket();
}

#endif
