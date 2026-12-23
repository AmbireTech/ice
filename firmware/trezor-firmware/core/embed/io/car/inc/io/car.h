/*
 * Ambire boards, [ambire_car]: a Shell Bluetooth car, driven by the radio
 * (nordic/trezor/trezor-ble/src/ble/car.c) for the car game.
 *
 * The game calls car_drive() all the time it is open: the first call starts
 * the search for a car, and when the calls stop the radio stops the car by
 * itself and lets it go. The link to the car is not paired or encrypted, and
 * nothing comes back from it but the car's name and charge.
 */

#pragma once

#include <trezor_types.h>

// car_drive()'s controls
#define CAR_FORWARD 0x01U
#define CAR_BACK 0x02U
#define CAR_LEFT 0x04U
#define CAR_RIGHT 0x08U
#define CAR_LIGHTS 0x10U
#define CAR_TURBO 0x20U

typedef enum {
  CAR_OFF = 0,          // not driving
  CAR_SEARCHING = 1,    // no car found yet
  CAR_CONNECTING = 2,   // one found: connecting
  CAR_READY = 3,        // it obeys
  CAR_UNSUPPORTED = 4,  // found one that does not know our commands
  CAR_NO_RADIO = 5,     // the radio does not answer (the airgap switch?)
  CAR_OLD_RADIO = 6,    // the radio's firmware knows no cars
  CAR_BT_OFF = 7,       // Bluetooth is switched off in the settings
} car_state_t;

#define CAR_NAME_SIZE 21
#define CAR_BATTERY_UNKNOWN 0xFFU

typedef struct {
  uint32_t state;            // car_state_t
  uint32_t battery;          // 0 to 100, or CAR_BATTERY_UNKNOWN
  char name[CAR_NAME_SIZE];  // printable ASCII, 0 terminated
} car_status_t;

// Holds the car at these controls (CAR_FORWARD, ...) until the next call
void car_drive(uint32_t controls);

// Stops the car and lets it go
void car_stop(void);

void car_get_status(car_status_t *status);
