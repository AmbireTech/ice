/*
 * Ambire boards, [ambire_car]: passes the car game's commands to the radio
 * and its answers back (io/car.h). The messages are car_proto.h's, in
 * nordic/trezor/trezor-ble/src/ble.
 */

#ifdef KERNEL_MODE

#include <trezor_rtl.h>

#include <io/ble.h>
#include <io/car.h>
#include <io/nrf.h>
#include <sys/irq.h>
#include <sys/systick.h>

#define CAR_MSG_DRIVE 0x01
#define CAR_MSG_STOP 0x02
#define CAR_MSG_STATUS 0x81

#define CAR_CONTROLS 0x3FU

// The radio stops the car after 600 ms without a command
#define REPEAT_MS 100
// It answers at least every 500 ms while a game is on; one that has not
// answered for this long has firmware from before the cars
#define SILENT_MS 2000
// Without a call for this long the game was cut short (the device slept, and
// the link to the radio was set up anew): the next call starts over
#define ENDED_MS 1000

typedef struct {
  bool driving;
  uint32_t controls;
  uint32_t sent_ms;
  uint32_t heard_ms;
  car_status_t status;
} car_driver_t;

static car_driver_t g_car = {0};

// In the radio link's interrupt
static void car_on_message(const uint8_t *data, uint32_t len) {
  car_driver_t *drv = &g_car;

  if (len < 3 || data[0] != CAR_MSG_STATUS || data[1] > CAR_UNSUPPORTED) {
    return;
  }

  drv->heard_ms = systick_ms();
  drv->status.state = data[1];
  drv->status.battery = data[2] <= 100 ? data[2] : CAR_BATTERY_UNKNOWN;

  // The name is whatever the car (or someone posing as one) advertises
  memset(drv->status.name, 0, sizeof(drv->status.name));
  for (uint32_t i = 0; i < CAR_NAME_SIZE - 1 && 3 + i < len; i++) {
    uint8_t c = data[3 + i];
    if (c == 0) {
      break;
    }
    drv->status.name[i] = (c >= 0x20 && c < 0x7F) ? (char)c : '?';
  }
}

void car_drive(uint32_t controls) {
  car_driver_t *drv = &g_car;
  uint32_t now = systick_ms();

  controls &= CAR_CONTROLS;

  if (!ble_get_enabled() || !nrf_is_running()) {
    // The radio's silence counts from when it is back
    drv->driving = false;
    return;
  }

  if (!drv->driving || now - drv->sent_ms >= ENDED_MS) {
    // Refused when it is registered already, which is as good
    (void)nrf_register_listener(NRF_SERVICE_CAR, car_on_message);
    irq_key_t key = irq_lock();
    memset(&drv->status, 0, sizeof(drv->status));
    drv->status.state = CAR_SEARCHING;
    drv->status.battery = CAR_BATTERY_UNKNOWN;
    drv->heard_ms = now;
    irq_unlock(key);
    drv->driving = true;
  } else if (controls == drv->controls && now - drv->sent_ms < REPEAT_MS) {
    return;
  }

  uint8_t msg[2] = {CAR_MSG_DRIVE, (uint8_t)controls};
  if (nrf_send_msg(NRF_SERVICE_CAR, msg, sizeof(msg), NULL, NULL)) {
    drv->controls = controls;
    drv->sent_ms = now;
  } else {
    // The queue is full: the next call, 25 ms later, sends it
    drv->sent_ms = now - REPEAT_MS;
  }
}

void car_stop(void) {
  car_driver_t *drv = &g_car;

  if (drv->driving) {
    uint8_t msg[1] = {CAR_MSG_STOP};
    // If it cannot be queued, the radio stops the car by itself
    (void)nrf_send_msg(NRF_SERVICE_CAR, msg, sizeof(msg), NULL, NULL);
  }
  drv->driving = false;
}

void car_get_status(car_status_t *status) {
  car_driver_t *drv = &g_car;

  memset(status, 0, sizeof(*status));
  status->battery = CAR_BATTERY_UNKNOWN;

  if (!ble_get_enabled()) {
    status->state = CAR_BT_OFF;
  } else if (!nrf_is_running()) {
    status->state = CAR_NO_RADIO;
  } else if (drv->driving) {
    irq_key_t key = irq_lock();
    if (systick_ms() - drv->heard_ms >= SILENT_MS) {
      status->state = CAR_OLD_RADIO;
    } else {
      *status = drv->status;
    }
    irq_unlock(key);
  }
}

#endif  // KERNEL_MODE
