#include <Arduino.h>
#include <Wire.h>

#include "htu21d.h"
#include "roomsensor.h"

constexpr uint8_t SDA_PIN = 15;
constexpr uint8_t SCL_PIN = 17;
constexpr uint8_t ADDR = 0x40;
constexpr uint8_t CMD_TEMPERATURE = 0xF3;   // "no hold": the bus stays free
constexpr uint8_t CMD_HUMIDITY = 0xF5;
constexpr uint32_t INTERVAL_MS = 60000;
constexpr uint32_t MEASURE_MS = 100;        // the slowest takes 85 ms

enum class Step : uint8_t { IDLE, TEMPERATURE, HUMIDITY };
static Step step = Step::IDLE;
static uint32_t stepMs;
static uint32_t waitMs;
static uint16_t rawTemp;
static bool working = false;

static bool command(uint8_t cmd)
{
    Wire.beginTransmission(ADDR);
    Wire.write(cmd);
    return Wire.endTransmission() == 0;
}

static bool readRaw(uint16_t &raw)
{
    uint8_t buf[3];
    if (Wire.requestFrom(ADDR, (uint8_t)sizeof(buf)) != sizeof(buf))
        return false;
    for (uint8_t &b : buf)
        b = Wire.read();
    return htu21dRaw(buf, raw);
}

static void next(Step s, uint32_t wait)
{
    step = s;
    stepMs = millis();
    waitMs = wait;
}

static void report(bool ok)
{
    if (ok != working)
        Serial.println(ok ? "room sensor found" : "room sensor stopped answering");
    working = ok;
}

void roomSensorBegin()
{
    Wire.begin(SDA_PIN, SCL_PIN, 100000U);
    Wire.setTimeOut(20);
    next(Step::IDLE, 2000);
}

bool roomSensorPoll(int16_t &tempC100, uint16_t &rhC100)
{
    if (millis() - stepMs < waitMs)
        return false;

    uint16_t raw;
    switch (step) {
    case Step::IDLE:
        if (command(CMD_TEMPERATURE)) {
            next(Step::TEMPERATURE, MEASURE_MS);
            return false;
        }
        break;
    case Step::TEMPERATURE:
        if (readRaw(rawTemp) && command(CMD_HUMIDITY)) {
            next(Step::HUMIDITY, MEASURE_MS);
            return false;
        }
        break;
    case Step::HUMIDITY:
        if (readRaw(raw)) {
            tempC100 = htu21dTemperature(rawTemp);
            rhC100 = htu21dHumidity(raw);
            report(true);
            next(Step::IDLE, INTERVAL_MS);
            return true;
        }
        break;
    }
    report(false);
    next(Step::IDLE, INTERVAL_MS);      // not fitted or not answering: try again later
    return false;
}
