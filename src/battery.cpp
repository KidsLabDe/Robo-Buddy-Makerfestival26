#include "battery.h"

#include <Wire.h>

#include "config.h"

namespace {

constexpr uint32_t SAMPLE_MS = 200;
constexpr int WINDOW = 5;  // samples averaged for the voltage, ~1 s
constexpr int EMPTY_SAMPLES = BATT_EMPTY_S * 1000 / SAMPLE_MS;
constexpr int CHARGE_MA = 20;  // above this the cell counts as charging

// INA226 registers
constexpr uint8_t REG_CONFIG = 0x00;
constexpr uint8_t REG_SHUNT = 0x01;  // 2.5 uV per bit, signed
constexpr uint8_t REG_BUS = 0x02;    // 1.25 mV per bit

// 16 samples averaged, 1.1 ms conversion for shunt and bus, continuous:
// a fresh value about every 35 ms, smooth enough to read every 200 ms.
constexpr uint16_t INA_CONFIG =
    0x4000 | (0b010 << 9) | (0b100 << 6) | (0b100 << 3) | 0b111;

portMUX_TYPE mux = portMUX_INITIALIZER_UNLOCKED;
BatteryState state;

float vWin[WINDOW];
int vCount = 0, vNext = 0;
float mA = 0;
int belowCount = 0;
uint32_t lastSample = 0;

bool writeReg(uint8_t reg, uint16_t v) {
  Wire.beginTransmission(INA226_ADDR);
  Wire.write(reg);
  Wire.write(v >> 8);
  Wire.write(v & 0xFF);
  return Wire.endTransmission() == 0;
}

bool readReg(uint8_t reg, uint16_t &out) {
  Wire.beginTransmission(INA226_ADDR);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom((uint8_t)INA226_ADDR, (uint8_t)2) != 2) return false;
  out = (uint16_t)Wire.read() << 8;
  out |= Wire.read();
  return true;
}

// Resting voltage -> state of charge. Rough, and too high while charging or
// too low under load, but good enough for a battery symbol. Same curve as
// robobuddy.py.
const float CURVE[][2] = {
    {3.50f, 0},  {3.60f, 5},  {3.70f, 15}, {3.75f, 25},
    {3.80f, 40}, {3.85f, 50}, {3.90f, 60}, {3.95f, 70},
    {4.00f, 80}, {4.08f, 90}, {4.15f, 100}};

uint8_t percentFor(float v) {
  constexpr int N = sizeof(CURVE) / sizeof(CURVE[0]);
  if (v <= CURVE[0][0]) return 0;
  for (int i = 1; i < N; i++) {
    if (v <= CURVE[i][0]) {
      float f = (v - CURVE[i - 1][0]) / (CURVE[i][0] - CURVE[i - 1][0]);
      return (uint8_t)lroundf(CURVE[i - 1][1] + f * (CURVE[i][1] - CURVE[i - 1][1]));
    }
  }
  return 100;
}

bool sample() {
  uint16_t rawBus, rawShunt;
  if (!readReg(REG_BUS, rawBus) || !readReg(REG_SHUNT, rawShunt)) return false;
  float v = rawBus * 1.25e-3f;
  // The INA226 counts current from the cell outwards as positive; flip it so
  // that charging is positive, like akku_strom() in robobuddy.py.
  float i = -(int16_t)rawShunt * 2.5e-6f / SHUNT_OHMS * 1000.0f;

  vWin[vNext] = v;
  vNext = (vNext + 1) % WINDOW;
  if (vCount < WINDOW) vCount++;
  // light smoothing, servo current is spiky
  mA = vCount == 1 ? i : mA + (i - mA) * 0.3f;
  return true;
}

// Builds the next state from the sample window. Returns the new state.
BatteryState evaluate(const BatteryState &prev) {
  BatteryState s = prev;
  float sum = 0, lo = 99, hi = 0;
  for (int k = 0; k < vCount; k++) {
    sum += vWin[k];
    lo = min(lo, vWin[k]);
    hi = max(hi, vWin[k]);
  }
  s.volts = vCount ? sum / vCount : 0;
  s.milliamps = (int)lroundf(mA);

  // Without a cell the charger puts a voltage on BAT+ that wanders around
  // 4.1-4.4 V within seconds; a real cell at rest moves by a few mV. Under
  // load a real cell moves more, but then current flows, which it cannot
  // without one (the servo boost runs from the cell only).
  bool inRange = s.volts >= 3.0f && s.volts <= 4.3f;
  bool steady = hi - lo < 0.08f;
  s.cell = inRange && (steady || -s.milliamps > 50);

  s.charging = s.cell && s.milliamps > CHARGE_MA;
  s.percent = s.cell ? percentFor(s.volts) : 0;
  s.low = s.cell && s.volts < BATT_LOW_V;

  if (!s.cell) {
    belowCount = 0;
    s.empty = false;
  } else if (s.empty) {
    if (s.volts > BATT_RECOVER_V) s.empty = false;
  } else {
    float limit = -s.milliamps > BATT_LOAD_MA ? BATT_EMPTY_LOAD_V : BATT_EMPTY_V;
    belowCount = s.volts < limit ? belowCount + 1 : 0;
    if (belowCount >= EMPTY_SAMPLES) {
      s.empty = true;
      belowCount = 0;
    }
  }
  return s;
}

void publish(const BatteryState &s) {
  portENTER_CRITICAL(&mux);
  state = s;
  portEXIT_CRITICAL(&mux);
}

}  // namespace

bool batteryBegin() {
  Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL, 400000);
  BatteryState s;
  s.present = writeReg(REG_CONFIG, INA_CONFIG);
  if (!s.present) {
    publish(s);
    return false;
  }
  delay(40);  // first conversion
  for (int k = 0; k < WINDOW; k++) {
    sample();
    delay(SAMPLE_MS / 4);
  }
  // A fresh start is not "empty" yet, but a cell that is clearly flat at
  // boot should not have to wait the full debounce time either.
  s = evaluate(s);
  if (s.cell && !s.charging && s.volts < BATT_EMPTY_V) s.empty = true;
  publish(s);
  lastSample = millis();
  return true;
}

bool batteryUpdate() {
  BatteryState prev = batteryState();
  if (!prev.present) return false;
  uint32_t now = millis();
  if (now - lastSample < SAMPLE_MS) return false;
  lastSample = now;
  if (!sample()) return false;  // a missed read is not worth reporting
  BatteryState s = evaluate(prev);
  publish(s);
  return s.cell != prev.cell || s.charging != prev.charging ||
         s.low != prev.low || s.empty != prev.empty;
}

BatteryState batteryState() {
  portENTER_CRITICAL(&mux);
  BatteryState s = state;
  portEXIT_CRITICAL(&mux);
  return s;
}
