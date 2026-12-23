/*
 * Ambire boards (CONFIG_AMBIRE_CAR): what Shell's Bluetooth toy cars
 * understand, and the messages about them on the link to the MCU. No Zephyr
 * in here: firmware/radio/cartest checks it on a computer.
 *
 * Two families, told apart by the name they advertise. Neither pairs or
 * encrypts the connection: whoever connects first drives.
 *   QCAR-xxxxxx (Brandbase, 2020 on): 16-byte frames under one AES-128 key
 *     that is the same in every car (gist scrool/e79d6a4c; Gadgetbridge).
 *   SL-<model> (Shell Racing Legends): 8 plain bytes
 *     (github mesailde/ShellRacingRemote, tmk907/RacingCarsController).
 */

#pragma once

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <string.h>

/* ---- the link to the MCU: service NRF_SERVICE_CAR (io/car/stm32u5/car.c) */

/* MCU to radio. DRIVE also starts the search, and has to keep coming. */
#define CAR_MSG_DRIVE 0x01 /* + controls */
#define CAR_MSG_STOP 0x02
/* Radio to MCU: + state, battery, name (CAR_NAME_LEN bytes, 0 padded) */
#define CAR_MSG_STATUS 0x81

#define CAR_NAME_LEN 20
#define CAR_BATTERY_UNKNOWN 0xFF

#define CAR_FORWARD 0x01
#define CAR_BACK 0x02
#define CAR_LEFT 0x04
#define CAR_RIGHT 0x08
#define CAR_LIGHTS 0x10
#define CAR_TURBO 0x20
/* What moves the car: cleared when the MCU goes quiet */
#define CAR_MOTION \
  (CAR_FORWARD | CAR_BACK | CAR_LEFT | CAR_RIGHT | CAR_TURBO)

typedef enum {
  CAR_STATE_OFF = 0,
  CAR_STATE_SEARCHING = 1,
  CAR_STATE_CONNECTING = 2,
  CAR_STATE_READY = 3,
  CAR_STATE_UNSUPPORTED = 4,
} car_state_t;

/* ---- the cars */

typedef enum { CAR_NONE = 0, CAR_QCAR, CAR_SL } car_kind_t;

#define CAR_FRAME_MAX 16

static const uint8_t CAR_QCAR_KEY[16] = {0x34, 0x52, 0x2A, 0x5B, 0x7A, 0x6E,
                                         0x49, 0x2C, 0x08, 0x09, 0x0A, 0x9D,
                                         0x8D, 0x2A, 0x23, 0xF8};

static inline car_kind_t car_kind_of(const uint8_t *name, size_t len) {
  if (len >= 5 && memcmp(name, "QCAR-", 5) == 0) {
    return CAR_QCAR;
  }
  if (len >= 3 && memcmp(name, "SL-", 3) == 0) {
    return CAR_SL;
  }
  return CAR_NONE;
}

/* The controls as the car's own frame; a QCAR's is still to be encrypted.
 * Opposite directions together are neither. Returns the frame's length. */
static inline size_t car_frame(car_kind_t kind, uint8_t controls,
                               uint8_t out[CAR_FRAME_MAX]) {
  bool fwd = (controls & CAR_FORWARD) != 0;
  bool back = (controls & CAR_BACK) != 0;
  bool left = (controls & CAR_LEFT) != 0;
  bool right = (controls & CAR_RIGHT) != 0;
  bool lights = (controls & CAR_LIGHTS) != 0;
  bool turbo = (controls & CAR_TURBO) != 0;

  memset(out, 0, CAR_FRAME_MAX);
  switch (kind) {
    case CAR_QCAR:
      out[1] = 'C';
      out[2] = 'T';
      out[3] = 'L';
      out[4] = fwd && !back;
      out[5] = back && !fwd;
      out[6] = left && !right;
      out[7] = right && !left;
      out[8] = !lights; /* 0 is on */
      out[9] = turbo ? 0x64 : 0x50;
      return 16;
    case CAR_SL:
      out[0] = 1;
      out[1] = fwd && !back;
      out[2] = back && !fwd;
      out[3] = left && !right;
      out[4] = right && !left;
      out[5] = lights;
      out[6] = turbo;
      return 8;
    default:
      return 0;
  }
}

/* The charge in a battery message (a QCAR's already decrypted) */
static inline uint8_t car_battery(car_kind_t kind, const uint8_t *data,
                                  size_t len) {
  size_t at = kind == CAR_QCAR ? 4 : 0;
  if (len != (kind == CAR_QCAR ? 16 : 1) || data[at] > 100) {
    return CAR_BATTERY_UNKNOWN;
  }
  return data[at];
}
