/* car.c in a made-up world: one clock, one car in the air, the MCU a queue of
 * messages. run.sh builds and runs it. */

#include <stdarg.h>
#include <stdlib.h>

#include "car.c"

#define CHECK(cond)                                              \
  do {                                                           \
    if (!(cond)) {                                               \
      printf("FAILED %s:%d in %s: %s\n", __FILE__, __LINE__, g_test, #cond); \
      exit(1);                                                   \
    }                                                            \
  } while (0)

static const char *g_test = "";
int64_t g_now = 1000;

void test_log(const char *level, const char *fmt, ...) {
  if (getenv("VERBOSE") == NULL) {
    return;
  }
  va_list args;
  va_start(args, fmt);
  printf("  %s %lld ", level, (long long)g_now);
  vprintf(fmt, args);
  printf("\n");
  va_end(args);
}

/* ---------------------------------------------------------- the world */

static struct {
  bool scanning, linked, connecting;
  bt_le_scan_cb_t *heard;
  struct bt_conn conn;
  bt_addr_le_t peer;
  int refs;
  const struct bt_conn_auth_cb *auth;
  bool auth_fails, holds_writes;
  int scan_fails;
  struct bt_gatt_discover_params *discover;
  struct bt_gatt_subscribe_params *sub;
  struct bt_gatt_read_params *read;
  void (*sent)(struct bt_conn *, void *);
  struct bt_gatt_write_params *request;
  uint8_t frame[16];
  uint16_t frame_len, frame_handle;
  int frames;
  uint8_t status[3 + CAR_NAME_LEN];
  int statuses;
} w;

int bt_conn_get_info(struct bt_conn *conn, struct bt_conn_info *info) {
  info->role = conn->role;
  return 0;
}
int bt_le_scan_start(const struct bt_le_scan_param *p, bt_le_scan_cb_t *cb) {
  CHECK(!w.scanning);
  if (w.scan_fails > 0) {
    w.scan_fails--;
    return -EIO;
  }
  w.scanning = true;
  w.heard = cb;
  return 0;
}
int bt_le_scan_stop(void) {
  CHECK(w.scanning);
  w.scanning = false;
  return 0;
}
int bt_conn_le_create(const bt_addr_le_t *peer, int create, int param,
                      struct bt_conn **conn) {
  /* Zephyr refuses to connect while it scans, and leaks an old reference */
  CHECK(!w.scanning && !w.linked && *conn == NULL);
  w.conn.role = BT_CONN_ROLE_CENTRAL;
  w.peer = *peer;
  w.connecting = true;
  w.refs++;
  *conn = &w.conn;
  return 0;
}
int bt_conn_disconnect(struct bt_conn *conn, uint8_t reason) {
  CHECK(conn == &w.conn);
  if (w.connecting) {
    w.connecting = false;
    car_conn_callbacks.connected(&w.conn, 0x02);
  } else if (w.linked) {
    w.linked = false;
    car_conn_callbacks.disconnected(&w.conn, 0x16);
  } else {
    return -ENOTCONN;
  }
  return 0;
}
void bt_conn_unref(struct bt_conn *conn) { w.refs--; }
int bt_conn_auth_cb_overlay(struct bt_conn *conn,
                            const struct bt_conn_auth_cb *cb) {
  w.auth = cb;
  return w.auth_fails ? -EALREADY : 0;
}
int bt_gatt_discover(struct bt_conn *conn, struct bt_gatt_discover_params *p) {
  w.discover = p;
  return 0;
}
int bt_gatt_subscribe(struct bt_conn *conn,
                      struct bt_gatt_subscribe_params *p) {
  w.sub = p;
  return 0;
}
int bt_gatt_read(struct bt_conn *conn, struct bt_gatt_read_params *p) {
  w.read = p;
  return 0;
}
static void frame_in(uint16_t handle, const void *data, uint16_t len) {
  CHECK(w.linked && len <= 16);
  memcpy(w.frame, data, len);
  w.frame_len = len;
  w.frame_handle = handle;
  w.frames++;
}
int bt_gatt_write_without_response_cb(struct bt_conn *conn, uint16_t handle,
                                      const void *data, uint16_t len, bool sign,
                                      void (*func)(struct bt_conn *, void *),
                                      void *user_data) {
  frame_in(handle, data, len);
  if (!w.holds_writes) {
    func(conn, user_data);
  }
  return 0;
}
int bt_gatt_write(struct bt_conn *conn, struct bt_gatt_write_params *p) {
  frame_in(p->handle, p->data, p->length);
  w.request = p;
  return 0;
}

void bt_data_parse(struct net_buf_simple *ad,
                   bool (*func)(struct bt_data *data, void *user_data),
                   void *user_data) {
  for (uint16_t i = 0; i + 1 < ad->len && ad->data[i] != 0;) {
    uint8_t len = ad->data[i];
    if (i + 1 + len > ad->len) {
      return;
    }
    struct bt_data d = {ad->data[i + 1], len - 1, &ad->data[i + 2]};
    if (!func(&d, user_data)) {
      return;
    }
    i += len + 1;
  }
}

static aes_encrypt_ctx g_enc;
static aes_decrypt_ctx g_dec;
psa_status_t psa_import_key(const psa_key_attributes_t *a, const uint8_t *key,
                            size_t len, psa_key_id_t *id) {
  CHECK(len == 16);
  aes_encrypt_key128(key, &g_enc);
  aes_decrypt_key128(key, &g_dec);
  *id = 7;
  return PSA_SUCCESS;
}
psa_status_t psa_cipher_encrypt(psa_key_id_t id, int alg, const uint8_t *in,
                                size_t in_len, uint8_t *out, size_t size,
                                size_t *len) {
  CHECK(id == 7 && in_len == 16 && size >= 16);
  aes_encrypt(in, out, &g_enc);
  *len = 16;
  return PSA_SUCCESS;
}
psa_status_t psa_cipher_decrypt(psa_key_id_t id, int alg, const uint8_t *in,
                                size_t in_len, uint8_t *out, size_t size,
                                size_t *len) {
  CHECK(id == 7 && in_len == 16 && size >= 16);
  aes_decrypt(in, out, &g_dec);
  *len = 16;
  return PSA_SUCCESS;
}

trz_packet_t *trz_comm_poll_car(k_timeout_t timeout) { return NULL; }
bool trz_comm_send_msg(int service, const uint8_t *data, uint32_t len) {
  CHECK(service == NRF_SERVICE_CAR && len == sizeof(w.status));
  memcpy(w.status, data, len);
  w.statuses++;
  return true;
}

/* ------------------------------------------------------------ helpers */

#define NO_MCU (-1)

/* Time passes; with controls the MCU repeats them, as its driver does */
static void pass(int64_t ms, int held) {
  static int64_t last;
  for (int64_t end = g_now + ms; g_now < end; g_now += TICK_MS) {
    if (held != NO_MCU && (g_now - last >= 100 || held != controls)) {
      uint8_t msg[2] = {CAR_MSG_DRIVE, (uint8_t)held};
      on_message(msg, 2);
      last = g_now;
    }
    step();
    report();
  }
}

static void hear_as(uint8_t adv, uint8_t name_type, const char *name,
                    int8_t rssi, uint8_t id) {
  uint8_t data[31] = {2, 0x01, 0x06};
  uint8_t len = (uint8_t)strlen(name);
  CHECK(len <= 26);
  data[3] = len + 1;
  data[4] = name_type;
  memcpy(&data[5], name, len);
  struct net_buf_simple ad = {data, 5 + len};
  bt_addr_le_t addr = {0, {id}};
  if (w.scanning) {
    w.heard(&addr, rssi, adv, &ad);
  }
}
static void hear(const char *name, int8_t rssi, uint8_t id) {
  hear_as(BT_GAP_ADV_TYPE_ADV_IND, BT_DATA_NAME_COMPLETE, name, rssi, id);
}

static void link_up(void) {
  CHECK(w.connecting);
  w.connecting = false;
  w.linked = true;
  car_conn_callbacks.connected(&w.conn, 0);
}

static void offers(uint32_t uuid, uint16_t handle, uint8_t props) {
  struct bt_uuid u = {uuid};
  struct bt_gatt_chrc c = {&u, handle, props};
  struct bt_gatt_attr a = {&c};
  CHECK(w.discover->func(&w.conn, &a, w.discover) == BT_GATT_ITER_CONTINUE);
}
static void offers_end(void) { w.discover->func(&w.conn, NULL, w.discover); }

/* From nothing to a car that drives */
static void get(const char *name) {
  pass(100, 0);
  hear(name, -50, 1);
  pass(SETTLE_MS + 100, 0);
  link_up();
  pass(40, 0);
  offers(0x2a00, 3, 0x02);
  if (name[0] == 'Q') {
    offers(0x10000, 0x21, BT_GATT_CHRC_WRITE_WITHOUT_RESP);
    offers(0x10001, 0x23, 0x10);
  } else {
    offers(0xfff1, 0x31, BT_GATT_CHRC_WRITE_WITHOUT_RESP | BT_GATT_CHRC_WRITE);
    offers(0x2a19, 0x33, 0x12);
  }
  offers_end();
  pass(60, 0);
  CHECK(phase == PHASE_DRIVE && w.status[1] == CAR_STATE_READY);
}

/* The plain frame the car got last */
static const uint8_t *got(void) {
  static uint8_t plain[16];
  memcpy(plain, w.frame, 16);
  if (chosen.kind == CAR_QCAR) {
    aes_decrypt(w.frame, plain, &g_dec);
  }
  return plain;
}
static bool still(void) {
  const uint8_t *f = got();
  int at = chosen.kind == CAR_QCAR ? 4 : 1;
  return !f[at] && !f[at + 1] && !f[at + 2] && !f[at + 3];
}

static void end(void) {
  uint8_t stop = CAR_MSG_STOP;
  on_message(&stop, 1);
  pass(1000, NO_MCU);
  CHECK(phase == PHASE_OFF && !w.linked && !w.connecting && !w.scanning);
  CHECK(w.refs == 0 && car == NULL && w.status[1] == CAR_STATE_OFF);
}

static void begin(const char *name) {
  g_test = name;
  memset(&w, 0, sizeof(w));
  CHECK(phase == PHASE_OFF);
}

/* -------------------------------------------------------------- tests */

/* Recorded from Shell's app: github.com/jenkings/BLE-RC-Car-ESP32 */
static const struct {
  uint8_t controls;
  uint8_t frame[16];
} RECORDED[] = {
#include "recorded.h"
};

static void test_recorded(void) {
  begin("QCAR frames are the app's");
  size_t n = sizeof(RECORDED) / sizeof(RECORDED[0]);
  CHECK(n == 15);
  get("QCAR-0A1B2C");
  for (size_t i = 0; i < n; i++) {
    pass(60, RECORDED[i].controls);
    CHECK(w.frame_len == 16 && w.frame_handle == 0x21);
    CHECK(memcmp(w.frame, RECORDED[i].frame, 16) == 0);
  }
  pass(60, CAR_LIGHTS);
  CHECK(got()[8] == 0);
  end();
}

static void test_sl(void) {
  begin("SL frames");
  get("SL-296 GTB");
  CHECK(strcmp((char *)&w.status[3], "SL-296 GTB") == 0);
  static const struct {
    uint8_t controls, frame[8];
  } want[] = {
      {0, {1, 0, 0, 0, 0, 0, 0, 0}},
      {CAR_FORWARD, {1, 1, 0, 0, 0, 0, 0, 0}},
      {CAR_BACK | CAR_LEFT, {1, 0, 1, 1, 0, 0, 0, 0}},
      {CAR_RIGHT | CAR_LIGHTS, {1, 0, 0, 0, 1, 1, 0, 0}},
      {CAR_FORWARD | CAR_TURBO, {1, 1, 0, 0, 0, 0, 1, 0}},
      {CAR_FORWARD | CAR_BACK | CAR_LEFT | CAR_RIGHT, {1, 0, 0, 0, 0, 0, 0, 0}},
  };
  for (size_t i = 0; i < sizeof(want) / sizeof(want[0]); i++) {
    pass(40, want[i].controls);
    CHECK(w.frame_len == 8 && w.frame_handle == 0x31);
    CHECK(memcmp(w.frame, want[i].frame, 8) == 0);
  }
  end();
}

static void test_dead_man(const char *car_name) {
  begin("the MCU goes quiet: the car stops, then is let go");
  get(car_name);
  pass(500, CAR_FORWARD | CAR_TURBO | CAR_LIGHTS);
  CHECK(!still());
  pass(QUIET_MS - 150, NO_MCU);
  CHECK(!still()); /* not at the first missed message */
  pass(200, NO_MCU);
  CHECK(still() && w.linked);
  int64_t since = g_now;
  while (w.linked) {
    pass(TICK_MS, NO_MCU);
    CHECK(still());
    CHECK(g_now - since < GONE_MS);
  }
  pass(100, NO_MCU);
  CHECK(phase == PHASE_OFF && w.refs == 0);
  /* and does not come back by itself */
  pass(20000, NO_MCU);
  CHECK(!w.scanning);
}

static void test_stop(void) {
  begin("leaving the game while driving: a last frame stands it still");
  get("SL-SF1000");
  pass(200, CAR_FORWARD);
  end();
  CHECK(still());
}

static void test_stuck_write(void) {
  begin("a write that never ends does not hold the link open");
  get("QCAR-0A1B2C");
  w.holds_writes = true;
  pass(500, CAR_FORWARD);
  int n = w.frames;
  pass(500, CAR_BACK);
  CHECK(w.frames == n); /* and nothing queues up behind it */
  end();
}

static void test_request_only(void) {
  begin("a control that wants a request gets one, one at a time");
  pass(100, 0);
  hear("SL-Shell Car", -50, 1);
  pass(SETTLE_MS + 100, 0);
  link_up();
  pass(40, 0);
  offers(0xfff1, 0x31, BT_GATT_CHRC_WRITE);
  offers_end();
  pass(200, CAR_FORWARD);
  CHECK(w.frames == 1 && w.request != NULL);
  w.request->func(&w.conn, 0, w.request);
  pass(40, CAR_FORWARD);
  CHECK(w.frames == 2 && got()[1] == 1);
  w.request->func(&w.conn, 0, w.request);
  end();
}

static void test_choice(void) {
  begin("the nearest car, and only cars");
  pass(100, 0);
  CHECK(w.scanning && w.status[1] == CAR_STATE_SEARCHING);
  hear("Headphones", -20, 9);
  hear("SLOW", -20, 9);
  hear("SL", -20, 9);
  hear("", -20, 9);
  hear_as(BT_GAP_ADV_TYPE_ADV_NONCONN_IND, BT_DATA_NAME_COMPLETE, "SL-x", -20, 9);
  pass(5000, 0);
  CHECK(w.scanning);
  hear("SL-F1-75", -80, 1);
  /* its name in the scan response, shortened */
  hear_as(BT_GAP_ADV_TYPE_SCAN_RSP, BT_DATA_NAME_SHORTENED, "QCAR-12", -40, 2);
  hear("SL-499P", -60, 3);
  pass(SETTLE_MS + 100, 0);
  CHECK(w.connecting && w.peer.val[0] == 2 && chosen.kind == CAR_QCAR);
  CHECK(w.status[1] == CAR_STATE_CONNECTING);
  end();
}

static void test_long_name(void) {
  begin("a name too long is cut");
  pass(100, 0);
  hear("SL-aaaaaaaaaaaaaaaaaaaaaaa", -50, 1);
  pass(SETTLE_MS + 100, 0);
  CHECK(w.connecting && chosen.name_len == CAR_NAME_LEN);
  end();
}

static void test_lost(void) {
  begin("a lost car is looked for again");
  get("SL-296 GTB");
  pass(200, CAR_FORWARD);
  w.linked = false;
  car_conn_callbacks.disconnected(&w.conn, 0x08);
  pass(100, CAR_FORWARD);
  CHECK(w.scanning && w.status[1] == CAR_STATE_SEARCHING && w.refs == 0);
  CHECK(w.status[3] == 0);
  /* a connection that fails, too */
  hear("SL-296 GTB", -50, 1);
  pass(SETTLE_MS + 100, 0);
  CHECK(w.connecting);
  w.connecting = false;
  car_conn_callbacks.connected(&w.conn, 0x3e);
  pass(100, 0);
  CHECK(w.scanning && w.refs == 0);
  end();
  begin("and driven again");
  get("QCAR-0A1B2C");
  end();
}

static void test_search_fails(void) {
  begin("a search that does not start is tried again");
  w.scan_fails = 3;
  pass(5 * RETRY_MS, 0);
  CHECK(w.scanning);
  end();
}

static void test_pairing(void) {
  begin("a car that asks to pair is refused and dropped");
  get("SL-296 GTB");
  CHECK(w.auth != NULL && w.auth->pairing_accept != NULL);
  CHECK(w.auth->pairing_accept(&w.conn, NULL) ==
        BT_SECURITY_ERR_PAIR_NOT_ALLOWED);
  pass(40, 0);
  CHECK(!w.linked);
  end();

  begin("and one that cannot be refused is dropped before anything else");
  w.auth_fails = true;
  pass(100, 0);
  hear("SL-296 GTB", -50, 1);
  pass(SETTLE_MS + 100, 0);
  link_up();
  pass(40, 0);
  CHECK(!w.linked && w.discover == NULL);
  end();
}

static void test_wallet_link(void) {
  begin("the wallet's own link is left alone");
  struct bt_conn host = {BT_CONN_ROLE_PERIPHERAL};
  struct bt_le_conn_param param = {0};
  car_conn_callbacks.connected(&host, 0);
  car_conn_callbacks.security_changed(&host, 4, BT_SECURITY_ERR_SUCCESS);
  CHECK(car_conn_callbacks.le_param_req(&host, &param));
  car_conn_callbacks.disconnected(&host, 0x13);
  CHECK(notes == 0 && w.auth == NULL);
  get("SL-296 GTB");
  CHECK(!car_conn_callbacks.le_param_req(&w.conn, &param));
  car_conn_callbacks.disconnected(&host, 0x13);
  pass(100, 0);
  CHECK(phase == PHASE_DRIVE);
  end();
}

static void test_unsupported(void) {
  begin("a car without the controls: said, and not tried again and again");
  pass(100, 0);
  hear("SL-New", -50, 1);
  pass(SETTLE_MS + 100, 0);
  link_up();
  pass(40, 0);
  offers(0x2a00, 3, 0x02);
  offers_end();
  pass(5000, 0);
  CHECK(w.status[1] == CAR_STATE_UNSUPPORTED && !w.linked && !w.scanning);
  CHECK(w.refs == 0);
  end();
}

static void test_battery(void) {
  begin("battery: SL");
  get("SL-296 GTB");
  CHECK(w.status[2] == CAR_BATTERY_UNKNOWN);
  uint8_t charge = 87;
  w.read->func(&w.conn, 0, w.read, &charge, 1);
  pass(40, 0);
  CHECK(w.status[2] == 87);
  charge = 200;
  w.sub->notify(&w.conn, w.sub, &charge, 1);
  pass(40, 0);
  CHECK(w.status[2] == CAR_BATTERY_UNKNOWN);
  uint8_t junk[200] = {50};
  w.sub->notify(&w.conn, w.sub, junk, sizeof(junk));
  w.sub->notify(&w.conn, w.sub, NULL, 0);
  pass(40, 0);
  CHECK(w.status[2] == CAR_BATTERY_UNKNOWN);
  end();

  begin("battery: QCAR");
  get("QCAR-0A1B2C");
  uint8_t plain[16] = {0, 'V', 'B', 'T', 64}, msg[16];
  aes_encrypt(plain, msg, &g_enc);
  w.sub->notify(&w.conn, w.sub, msg, 16);
  pass(40, 0);
  CHECK(w.status[2] == 64);
  w.sub->notify(&w.conn, w.sub, msg, 3);
  pass(40, 0);
  CHECK(w.status[2] == 64); /* too short to mean anything */
  end();
}

static void test_junk(void) {
  begin("junk from the MCU's side starts nothing");
  uint8_t junk[] = {0x55, 1, 2};
  on_message(junk, 3);
  on_message(junk, 0);
  uint8_t half = CAR_MSG_DRIVE;
  on_message(&half, 1);
  pass(100, NO_MCU);
  CHECK(phase == PHASE_OFF && !w.scanning && w.status[1] == CAR_STATE_OFF);
}

int main(void) {
  CHECK(key_init());
  test_junk();
  test_recorded();
  test_sl();
  test_dead_man("QCAR-0A1B2C");
  test_dead_man("SL-296 GTB");
  test_stop();
  test_stuck_write();
  test_request_only();
  test_choice();
  test_long_name();
  test_lost();
  test_search_fails();
  test_pairing();
  test_wallet_link();
  test_unsupported();
  test_battery();
  printf("car: all tests passed\n");
  return 0;
}
