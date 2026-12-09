#pragma once
#include <Arduino.h>

// Battery monitoring through the powerboard's INA226 (see config.h).
//
// The INA226 is read in the main loop; the web server only ever looks at the
// last snapshot, batteryState(), which is safe to call from any task.

struct BatteryState {
  bool present = false;    // the INA226 answers on I2C
  bool cell = false;       // a real cell is plugged in (see battery.cpp)
  float volts = 0;         // cell voltage, averaged over about a second
  int milliamps = 0;       // + = flowing into the cell (charging),
                           // - = the robot is drawing from it
  bool charging = false;
  uint8_t percent = 0;     // rough, from the resting voltage
  bool low = false;        // below BATT_LOW_V
  bool empty = false;      // below the empty limit for BATT_EMPTY_S, latched
                           // until the cell recovers above BATT_RECOVER_V
};

// Starts I2C, configures the INA226 and takes a first second of samples, so
// batteryState() is meaningful right away. Returns false without an INA226;
// then everything else is a no-op and the state stays "not present".
bool batteryBegin();

// Call from loop(). Samples every 200 ms, returns true when the state changed
// in a way worth showing (charging, low, empty or cell presence).
bool batteryUpdate();

BatteryState batteryState();
