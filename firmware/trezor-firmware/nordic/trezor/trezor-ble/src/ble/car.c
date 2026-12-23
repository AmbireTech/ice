/*
 * Ambire boards (CONFIG_AMBIRE_CAR): the radio drives a Shell Bluetooth car
 * for the MCU's car game (io/car). It looks for one by name, connects to the
 * nearest, finds its controls and repeats the MCU's commands to it.
 *
 * The car never outlives the game: DRIVE has to keep coming. Without one for
 * QUIET_MS the car is told to stand still; after GONE_MS the link is closed.
 *
 * There is no pairing and no encryption: these cars have neither. Pairing is
 * refused on this link, so nothing posing as a car can become one of the
 * wallet's bonds, and all that reaches the MCU from it is a name and a charge.
 *
 * One thread owns the state. Bluetooth's callbacks only leave it notes.
 */

#include <zephyr/kernel.h>

#include <zephyr/bluetooth/bluetooth.h>
#include <zephyr/bluetooth/conn.h>
#include <zephyr/bluetooth/gatt.h>
#include <zephyr/bluetooth/hci.h>
#include <zephyr/bluetooth/uuid.h>
#include <zephyr/logging/log.h>
#include <zephyr/sys/atomic.h>

#include <psa/crypto.h>

#include <trz_comm/trz_comm.h>

#include "car.h"
#include "car_proto.h"

LOG_MODULE_REGISTER(ble_car);

#define TICK_MS 20
#define QUIET_MS 600
#define GONE_MS 3000
#define STATUS_MS 500
/* From the first car heard to choosing the nearest */
#define SETTLE_MS 1000
#define RETRY_MS 500
#define DISCOVER_MS 10000
/* For the last "stand still" to go out before the link is closed */
#define FAREWELL_MS 300
/* An unchanged command is repeated: a QCAR stops without, an SL needs none */
#define REPEAT_QCAR_MS 20
#define REPEAT_SL_MS 100

/* 15-30 ms, supervision 2 s */
#define CAR_CONN_PARAM BT_LE_CONN_PARAM(12, 24, 0, 200)

#define UUID_QCAR(_last)                                         \
  BT_UUID_DECLARE_128(BT_UUID_128_ENCODE(0xd44bc439, 0xabfd, 0x45a2, 0xb575, \
                                         0x925416129600 + (_last)))
#define UUID_SL_CONTROL BT_UUID_DECLARE_16(0xfff1)

typedef enum {
  PHASE_OFF,
  PHASE_SEARCH,
  PHASE_CONNECT,
  PHASE_DISCOVER,
  PHASE_DRIVE,
  PHASE_FAREWELL,
  PHASE_CLOSE,       /* disconnect asked, not confirmed yet */
  PHASE_UNSUPPORTED, /* until the game is closed */
} phase_t;

/* ---- notes from the callbacks */

enum { NOTE_CONNECTED, NOTE_CLOSED, NOTE_DISCOVERED, NOTE_BATTERY, NOTE_DROP };
static atomic_t notes = ATOMIC_INIT(0);
static atomic_t writing = ATOMIC_INIT(0);

typedef struct {
  bt_addr_le_t addr;
  int8_t rssi;
  int64_t since;
  uint8_t name[CAR_NAME_LEN];
  uint8_t name_len;
  car_kind_t kind; /* CAR_NONE: none heard yet */
} candidate_t;

static struct k_spinlock found_lock;
static candidate_t found;
static uint8_t battery_msg[CAR_FRAME_MAX];
static uint8_t battery_len;

/* ---- the thread's own */

static phase_t phase = PHASE_OFF;
static int64_t phase_since;
static bool searching; /* the scan is running */
static bool wanted;
static uint8_t controls;
static int64_t last_drive;

static struct bt_conn *car;
static candidate_t chosen;
static uint8_t battery = CAR_BATTERY_UNKNOWN;

static uint16_t control_handle;
static uint8_t control_props;
static uint16_t battery_handle;

static uint8_t sent[CAR_FRAME_MAX];
static int64_t sent_at;
static bool sent_any;

static psa_key_id_t qcar_key;

static void enter(phase_t next) {
  phase = next;
  phase_since = k_uptime_get();
}

/* ---- search */

typedef struct {
  const uint8_t *data;
  uint8_t len;
} ad_name_t;

static bool ad_find_name(struct bt_data *data, void *user_data) {
  ad_name_t *name = user_data;
  if (data->type == BT_DATA_NAME_COMPLETE ||
      data->type == BT_DATA_NAME_SHORTENED) {
    name->data = data->data;
    name->len = data->data_len;
    return false;
  }
  return true;
}

static void on_heard(const bt_addr_le_t *addr, int8_t rssi, uint8_t type,
                     struct net_buf_simple *ad) {
  /* the name may be in the advertisement or in the scan response */
  if (type != BT_GAP_ADV_TYPE_ADV_IND && type != BT_GAP_ADV_TYPE_SCAN_RSP) {
    return;
  }

  ad_name_t name = {0};
  bt_data_parse(ad, ad_find_name, &name);
  car_kind_t kind = name.len > 0 ? car_kind_of(name.data, name.len) : CAR_NONE;
  if (kind == CAR_NONE) {
    return;
  }

  k_spinlock_key_t key = k_spin_lock(&found_lock);
  if (found.kind == CAR_NONE || rssi > found.rssi) {
    if (found.kind == CAR_NONE) {
      found.since = k_uptime_get();
    }
    found.kind = kind;
    found.rssi = rssi;
    bt_addr_le_copy(&found.addr, addr);
    found.name_len = MIN(name.len, CAR_NAME_LEN);
    memcpy(found.name, name.data, found.name_len);
  }
  k_spin_unlock(&found_lock, key);
}

static void search(void) {
  k_spinlock_key_t key = k_spin_lock(&found_lock);
  found.kind = CAR_NONE;
  k_spin_unlock(&found_lock, key);

  battery = CAR_BATTERY_UNKNOWN;
  chosen.name_len = 0;

  /* active: some cars give their name only when asked. Half of the time, so
   * the wallet's own advertising keeps going */
  static const struct bt_le_scan_param param = {
      .type = BT_LE_SCAN_TYPE_ACTIVE,
      .options = BT_LE_SCAN_OPT_NONE,
      .interval = BT_GAP_SCAN_FAST_INTERVAL,
      .window = BT_GAP_SCAN_FAST_WINDOW,
  };
  int err = bt_le_scan_start(&param, on_heard);
  searching = err == 0;
  if (!searching) {
    LOG_WRN("search did not start (err %d), trying again", err);
  }
  enter(PHASE_SEARCH);
}

static void search_stop(void) {
  int err = searching ? bt_le_scan_stop() : 0;
  if (err != 0) {
    LOG_WRN("search did not stop (err %d)", err);
  }
  searching = false;
}

/* ---- the link */

static enum bt_security_err refuse_pairing(
    struct bt_conn *conn, const struct bt_conn_pairing_feat *const feat) {
  LOG_WRN("the car asked to pair: refused");
  atomic_set_bit(&notes, NOTE_DROP);
  return BT_SECURITY_ERR_PAIR_NOT_ALLOWED;
}

static const struct bt_conn_auth_cb car_auth = {
    .pairing_accept = refuse_pairing,
};

static void on_connected(struct bt_conn *conn, uint8_t err) {
  if (!car_is_link(conn)) {
    return;
  }
  if (err != 0) {
    LOG_WRN("no connection to the car (err 0x%02x)", err);
    atomic_set_bit(&notes, NOTE_CLOSED);
    return;
  }
  /* before anything the car sends is handled: this is the host's RX thread */
  err = bt_conn_auth_cb_overlay(conn, &car_auth) != 0;
  if (err != 0) {
    LOG_ERR("pairing cannot be refused: car let go");
  }
  atomic_set_bit(&notes, err == 0 ? NOTE_CONNECTED : NOTE_DROP);
}

static void on_disconnected(struct bt_conn *conn, uint8_t reason) {
  if (car_is_link(conn)) {
    LOG_INF("car gone (reason 0x%02x)", reason);
    atomic_set_bit(&notes, NOTE_CLOSED);
  }
}

static bool on_param_request(struct bt_conn *conn,
                             struct bt_le_conn_param *param) {
  /* the cars ask for intervals too long to steer with */
  return !car_is_link(conn);
}

static void on_security(struct bt_conn *conn, bt_security_t level,
                        enum bt_security_err err) {
  if (car_is_link(conn)) {
    LOG_WRN("security on the car's link (level %d, err %d)", level, err);
    atomic_set_bit(&notes, NOTE_DROP);
  }
}

BT_CONN_CB_DEFINE(car_conn_callbacks) = {
    .connected = on_connected,
    .disconnected = on_disconnected,
    .le_param_req = on_param_request,
    .security_changed = on_security,
};

static void link_close(void) {
  int err = bt_conn_disconnect(car, BT_HCI_ERR_REMOTE_USER_TERM_CONN);
  if (err != 0 && err != -ENOTCONN) {
    LOG_WRN("disconnect failed (err %d)", err);
  }
  enter(PHASE_CLOSE);
}

/* ---- what the car offers */

static uint8_t on_attribute(struct bt_conn *conn,
                            const struct bt_gatt_attr *attr,
                            struct bt_gatt_discover_params *params) {
  if (attr == NULL) {
    atomic_set_bit(&notes, NOTE_DISCOVERED);
    return BT_GATT_ITER_STOP;
  }

  const struct bt_gatt_chrc *chrc = attr->user_data;
  bool qcar = chosen.kind == CAR_QCAR;
  if (bt_uuid_cmp(chrc->uuid, qcar ? UUID_QCAR(0) : UUID_SL_CONTROL) == 0) {
    control_handle = chrc->value_handle;
    control_props = chrc->properties;
  } else if (bt_uuid_cmp(chrc->uuid, qcar ? UUID_QCAR(1)
                                          : BT_UUID_BAS_BATTERY_LEVEL) == 0) {
    battery_handle = chrc->value_handle;
  }
  return BT_GATT_ITER_CONTINUE;
}

static void discover(void) {
  static struct bt_gatt_discover_params params;

  control_handle = 0;
  battery_handle = 0;
  params = (struct bt_gatt_discover_params){
      .func = on_attribute,
      .start_handle = BT_ATT_FIRST_ATTRIBUTE_HANDLE,
      .end_handle = BT_ATT_LAST_ATTRIBUTE_HANDLE,
      .type = BT_GATT_DISCOVER_CHARACTERISTIC,
  };
  enter(PHASE_DISCOVER);
  int err = bt_gatt_discover(car, &params);
  if (err != 0) {
    LOG_WRN("discovery failed (err %d)", err);
    link_close();
  }
}

/* ---- its battery */

static void battery_note(const void *data, uint16_t len) {
  k_spinlock_key_t key = k_spin_lock(&found_lock);
  battery_len = MIN(len, sizeof(battery_msg));
  memcpy(battery_msg, data, battery_len);
  k_spin_unlock(&found_lock, key);
  atomic_set_bit(&notes, NOTE_BATTERY);
}

static uint8_t on_battery(struct bt_conn *conn,
                          struct bt_gatt_subscribe_params *params,
                          const void *data, uint16_t len) {
  if (data != NULL) {
    battery_note(data, len);
  }
  return BT_GATT_ITER_CONTINUE;
}

static uint8_t on_battery_read(struct bt_conn *conn, uint8_t err,
                               struct bt_gatt_read_params *params,
                               const void *data, uint16_t len) {
  if (err == 0 && data != NULL) {
    battery_note(data, len);
  }
  return BT_GATT_ITER_STOP;
}

/* Not worth losing the car over: without it the charge is just not shown */
static void battery_watch(void) {
  static struct bt_gatt_subscribe_params sub;
  static struct bt_gatt_discover_params sub_discover;
  static struct bt_gatt_read_params read;

  if (battery_handle == 0) {
    return;
  }

  memset(&sub, 0, sizeof(sub));
  sub.notify = on_battery;
  sub.value = BT_GATT_CCC_NOTIFY;
  sub.value_handle = battery_handle;
  sub.ccc_handle = BT_GATT_AUTO_DISCOVER_CCC_HANDLE;
  sub.end_handle = BT_ATT_LAST_ATTRIBUTE_HANDLE;
  sub.disc_params = &sub_discover;
  /* gone with the link, not kept for the next one */
  atomic_set_bit(sub.flags, BT_GATT_SUBSCRIBE_FLAG_VOLATILE);
  int err = bt_gatt_subscribe(car, &sub);
  if (err != 0) {
    LOG_WRN("no battery notifications (err %d)", err);
  }

  if (chosen.kind == CAR_SL) {
    memset(&read, 0, sizeof(read));
    read.func = on_battery_read;
    read.handle_count = 1;
    read.single.handle = battery_handle;
    err = bt_gatt_read(car, &read);
    if (err != 0) {
      LOG_WRN("battery not read (err %d)", err);
    }
  }
}

/* One AES-128 block with the QCARs' key */
static bool qcar_aes(bool encrypt, const uint8_t in[16], uint8_t out[16]) {
  size_t len = 0;
  psa_status_t status =
      encrypt ? psa_cipher_encrypt(qcar_key, PSA_ALG_ECB_NO_PADDING, in, 16,
                                   out, 16, &len)
              : psa_cipher_decrypt(qcar_key, PSA_ALG_ECB_NO_PADDING, in, 16,
                                   out, 16, &len);
  if (status != PSA_SUCCESS || len != 16) {
    LOG_ERR("AES failed (%d)", (int)status);
    return false;
  }
  return true;
}

static void battery_update(void) {
  uint8_t msg[CAR_FRAME_MAX];
  k_spinlock_key_t key = k_spin_lock(&found_lock);
  uint8_t len = battery_len;
  memcpy(msg, battery_msg, sizeof(msg));
  k_spin_unlock(&found_lock, key);

  if (chosen.kind == CAR_QCAR) {
    uint8_t plain[16];
    if (len != 16 || !qcar_aes(false, msg, plain)) {
      return;
    }
    memcpy(msg, plain, 16);
  }
  battery = car_battery(chosen.kind, msg, len);
}

/* ---- driving */

static void on_written(struct bt_conn *conn, void *user_data) {
  atomic_clear(&writing);
}

static void on_write_answer(struct bt_conn *conn, uint8_t err,
                            struct bt_gatt_write_params *params) {
  if (err != 0) {
    LOG_WRN("the car refused a command (err 0x%02x)", err);
  }
  atomic_clear(&writing);
}

/* One command at a time, the newest: none queue up behind a weak link */
static void drive(uint8_t now_controls) {
  static uint8_t out[CAR_FRAME_MAX];
  static struct bt_gatt_write_params params;

  if (atomic_get(&writing) != 0) {
    return;
  }

  uint8_t plain[CAR_FRAME_MAX];
  size_t len = car_frame(chosen.kind, now_controls, plain);
  int64_t repeat = chosen.kind == CAR_QCAR ? REPEAT_QCAR_MS : REPEAT_SL_MS;
  int64_t now = k_uptime_get();
  if (sent_any && memcmp(sent, plain, len) == 0 && now - sent_at < repeat) {
    return;
  }

  if (chosen.kind != CAR_QCAR) {
    memcpy(out, plain, len);
  } else if (!qcar_aes(true, plain, out)) {
    return;
  }

  atomic_set(&writing, 1);
  int err;
  if ((control_props & BT_GATT_CHRC_WRITE_WITHOUT_RESP) != 0) {
    err = bt_gatt_write_without_response_cb(car, control_handle, out, len,
                                            false, on_written, NULL);
  } else {
    params = (struct bt_gatt_write_params){
        .func = on_write_answer,
        .handle = control_handle,
        .data = out,
        .length = len,
    };
    err = bt_gatt_write(car, &params);
  }
  if (err != 0) {
    atomic_clear(&writing);
    LOG_WRN("command not sent (err %d)", err);
    return;
  }
  memcpy(sent, plain, sizeof(sent));
  sent_at = now;
  sent_any = true;
}

/* ---- the MCU */

static car_state_t state_now(void) {
  switch (phase) {
    case PHASE_SEARCH:
      return CAR_STATE_SEARCHING;
    case PHASE_CONNECT:
    case PHASE_DISCOVER:
      return CAR_STATE_CONNECTING;
    case PHASE_DRIVE:
      return CAR_STATE_READY;
    case PHASE_UNSUPPORTED:
      return CAR_STATE_UNSUPPORTED;
    case PHASE_FAREWELL:
    case PHASE_CLOSE:
      return wanted ? CAR_STATE_SEARCHING : CAR_STATE_OFF;
    default:
      return CAR_STATE_OFF;
  }
}

/* On every change, and now and then in case one was lost */
static void report(void) {
  static uint8_t last[3 + CAR_NAME_LEN];
  static int64_t last_at;

  uint8_t msg[3 + CAR_NAME_LEN] = {CAR_MSG_STATUS, state_now(), battery};
  memcpy(&msg[3], chosen.name, chosen.name_len);

  int64_t now = k_uptime_get();
  bool changed = memcmp(last, msg, sizeof(msg)) != 0;
  if (changed || (phase != PHASE_OFF && now - last_at >= STATUS_MS)) {
    if (trz_comm_send_msg(NRF_SERVICE_CAR, msg, sizeof(msg))) {
      memcpy(last, msg, sizeof(msg));
      last_at = now;
    }
  }
}

static void on_message(const uint8_t *data, uint16_t len) {
  if (len >= 2 && data[0] == CAR_MSG_DRIVE) {
    wanted = true;
    controls = data[1];
    last_drive = k_uptime_get();
  } else if (len >= 1 && data[0] == CAR_MSG_STOP) {
    wanted = false;
  } else {
    LOG_WRN("unknown car message (%u bytes)", len);
  }
}

/* ---- the thread */

static void link_lost(void) {
  if (car != NULL) {
    bt_conn_unref(car);
    car = NULL;
  }
  atomic_clear(&writing);
  atomic_clear(&notes);
  if (phase == PHASE_UNSUPPORTED) {
    return;
  }
  if (wanted) {
    search();
  } else {
    chosen.name_len = 0;
    enter(PHASE_OFF);
  }
}

static void step(void) {
  int64_t now = k_uptime_get();
  int64_t in_phase = now - phase_since;

  if (wanted && now - last_drive >= GONE_MS) {
    LOG_WRN("the MCU went quiet: car let go");
    wanted = false;
  }

  if (atomic_test_and_clear_bit(&notes, NOTE_CLOSED)) {
    link_lost();
    return;
  }
  if (atomic_test_and_clear_bit(&notes, NOTE_DROP) && car != NULL) {
    link_close();
    return;
  }

  switch (phase) {
    case PHASE_OFF:
      if (wanted) {
        search();
      }
      break;

    case PHASE_SEARCH: {
      if (!wanted) {
        search_stop();
        chosen.name_len = 0;
        enter(PHASE_OFF);
        break;
      }
      k_spinlock_key_t key = k_spin_lock(&found_lock);
      candidate_t nearest = found;
      k_spin_unlock(&found_lock, key);
      if (nearest.kind == CAR_NONE) {
        if (!searching && in_phase >= RETRY_MS) {
          search();
        }
        break;
      }
      if (now - nearest.since < SETTLE_MS) {
        break;
      }
      search_stop();
      chosen = nearest;
      sent_any = false;
      atomic_clear(&notes);
      int err = bt_conn_le_create(&chosen.addr, BT_CONN_LE_CREATE_CONN,
                                  CAR_CONN_PARAM, &car);
      if (err != 0) {
        LOG_WRN("cannot connect (err %d)", err);
        car = NULL;
        search();
        break;
      }
      enter(PHASE_CONNECT);
      break;
    }

    case PHASE_CONNECT:
      if (!wanted) {
        link_close(); /* gives up the attempt */
      } else if (atomic_test_and_clear_bit(&notes, NOTE_CONNECTED)) {
        discover();
      }
      break;

    case PHASE_DISCOVER:
      if (!wanted || in_phase >= DISCOVER_MS) {
        link_close();
      } else if (atomic_test_and_clear_bit(&notes, NOTE_DISCOVERED)) {
        if (control_handle == 0) {
          LOG_WRN("a car without the controls we know");
          int err = bt_conn_disconnect(car, BT_HCI_ERR_REMOTE_USER_TERM_CONN);
          if (err != 0) {
            LOG_WRN("disconnect failed (err %d)", err);
          }
          enter(PHASE_UNSUPPORTED);
        } else {
          battery_watch();
          enter(PHASE_DRIVE);
        }
      }
      break;

    case PHASE_DRIVE:
      if (atomic_test_and_clear_bit(&notes, NOTE_BATTERY)) {
        battery_update();
      }
      if (!wanted) {
        enter(PHASE_FAREWELL);
      } else if (now - last_drive >= QUIET_MS) {
        drive(controls & ~CAR_MOTION);
      } else {
        drive(controls);
      }
      break;

    case PHASE_FAREWELL: {
      /* still, and the car has it: the last frame sent says so and is out */
      uint8_t still[CAR_FRAME_MAX];
      size_t len = car_frame(chosen.kind, controls & ~CAR_MOTION, still);
      bool done = sent_any && memcmp(sent, still, len) == 0 &&
                  atomic_get(&writing) == 0;
      if (done || in_phase >= FAREWELL_MS) {
        link_close();
      } else {
        drive(controls & ~CAR_MOTION);
      }
      break;
    }

    case PHASE_CLOSE:
      /* the controller ends every link within its supervision timeout */
      break;

    case PHASE_UNSUPPORTED:
      if (!wanted && car == NULL) {
        chosen.name_len = 0;
        enter(PHASE_OFF);
      }
      break;
  }
}

static bool key_init(void) {
  psa_key_attributes_t attr = PSA_KEY_ATTRIBUTES_INIT;
  psa_set_key_type(&attr, PSA_KEY_TYPE_AES);
  psa_set_key_bits(&attr, 128);
  psa_set_key_algorithm(&attr, PSA_ALG_ECB_NO_PADDING);
  psa_set_key_usage_flags(&attr, PSA_KEY_USAGE_ENCRYPT | PSA_KEY_USAGE_DECRYPT);
  psa_status_t status = psa_crypto_init();
  if (status == PSA_SUCCESS) {
    status = psa_import_key(&attr, CAR_QCAR_KEY, sizeof(CAR_QCAR_KEY),
                            &qcar_key);
  }
  if (status != PSA_SUCCESS) {
    LOG_ERR("no AES key for the QCARs (%d)", (int)status);
  }
  return status == PSA_SUCCESS;
}

static void car_thread(void) {
  bool ready = false;

  for (;;) {
    trz_packet_t *msg =
        trz_comm_poll_car(phase == PHASE_OFF ? K_FOREVER : K_MSEC(TICK_MS));
    if (msg != NULL) {
      on_message(msg->data, msg->len);
      k_free(msg);
    }
    /* the first message comes long after ble_init() */
    ready = ready || key_init();
    step();
    report();
  }
}

K_THREAD_DEFINE(car_thread_id, 2560, car_thread, NULL, NULL, NULL, 7, 0, 0);
