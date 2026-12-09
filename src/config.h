#pragma once

// ---------------------------------------------------------------- hardware --
// Waveshare ESP32-C6-Zero on the powerboard Rev 0.2 (hardware/powerboard/).
// The board's README has the full pin table.
//
// Continuous rotation servos (tank drive, dragwheel at the back) on the
// powerboard's servo ports: Servo 1 = GPIO19, Servo 2 = GPIO18 (Servo 3/4 =
// GPIO16/17 are unused here). The wheels are wired like in robobuddy.py from
// makerSpaceOS: left wheel on Servo 2, right wheel on Servo 1. If the robot
// turns when it should drive straight, swap these two.
#define PIN_SERVO_LEFT   18  // Servo 2
#define PIN_SERVO_RIGHT  19  // Servo 1

// The servo ports get 5 V from a boost converter that only runs while this pin
// is high, and only with a battery plugged in (even on USB). Low disconnects
// the rail from the cell completely. 100k pull-down on the board.
#define PIN_SERVO_EN     15

// A continuous servo spins one way for pulses > neutral and the other way for
// pulses < neutral. The two wheels face opposite directions, so one of them
// has to be mirrored.
#define SERVO_LEFT_INVERT   false
#define SERVO_RIGHT_INVERT  true

#define SERVO_NEUTRAL_US 1500  // "stop" pulse, per-servo trim is added on top
#define SERVO_SPAN_US     450  // deviation from neutral at full throttle
#define SERVO_RAMP_MS     200  // 0 -> full speed takes this long; halves the
                               // current peaks that trip the cell protection
#define SERVO_EN_SETTLE_MS 50  // boost start-up before the first pulse

// GC9A01 1.28" round TFT, connected to the powerboard's display header J4
// (VCC GND SCL SDA DC CS RST) by a short cable.
#define PIN_TFT_SCK   4
#define PIN_TFT_MOSI  5
#define PIN_TFT_DC   20
#define PIN_TFT_CS   21
#define PIN_TFT_RST   3  // drive reset from a GPIO, do NOT tie it to 5V

#define TFT_ROTATION 2  // 0/1/2/3 in 90° steps; 2 = display mounted upside down
                        // in the housing, as on the powerboard build
#define TFT_SPI_HZ   40000000

// I2C bus of the powerboard: both I2C ports and the INA226 battery monitor,
// 4.7k pull-ups on the board.
#define PIN_I2C_SDA  14
#define PIN_I2C_SCL  22

// INA226 with a 10 mOhm shunt between the cell and everything else: measures
// the cell voltage and the current into (charging) and out of the cell.
#define INA226_ADDR  0x45
#define SHUNT_OHMS   0.010f

// Battery limits, the same as robobuddy.py in makerSpaceOS.
#define BATT_LOW_V        3.60f  // warn on the control page
#define BATT_EMPTY_V      3.50f  // at rest: stop the servos, go to sleep
#define BATT_EMPTY_LOAD_V 3.30f  // while driving (> 200 mA) the voltage sags
#define BATT_LOAD_MA      200
#define BATT_EMPTY_S      5      // this long below the limit before acting
#define BATT_RECOVER_V    3.70f  // servos unlock again above this (charging)
#define BATT_SLEEP_S      3600   // asleep: wake up this often to check again

// ------------------------------------------------------------------ network --
// Standalone: the robot always opens its own WiFi and never joins another one,
// so there are no home-network credentials anywhere in this project.
//
// The network is named AP_SSID_PREFIX plus the robot's five-character code,
// e.g. "MF26-0HMFS", so several robots in one room each get their own.
#define AP_SSID_PREFIX "MF26-"

// The password is not a secret worth keeping: it is shown as a QR code on the
// robot's own display to anyone standing in front of it. It only stops other
// people's phones joining by accident. WPA2 needs at least 8 characters.
#define AP_PASS "mf26-robot"

// ----------------------------------------------------------------- behaviour --
#define DRIVE_TIMEOUT_MS 700   // no command for this long -> stop
#define SERVO_IDLE_MS   2000   // stop pulsing after standing still this long
