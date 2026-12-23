/* What car.c uses of Zephyr, for test_car.c: types as in Zephyr's headers,
 * functions that note what they were asked. */
#pragma once

#include <errno.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#include "aes.h"

#define CONFIG_AMBIRE_CAR 1

#define MIN(a, b) ((a) < (b) ? (a) : (b))

/* ---- kernel */
extern int64_t g_now;
static inline int64_t k_uptime_get(void) { return g_now; }
typedef int k_timeout_t;
#define K_FOREVER (-1)
#define K_MSEC(ms) (ms)
struct k_spinlock {
  int unused;
};
typedef int k_spinlock_key_t;
static inline k_spinlock_key_t k_spin_lock(struct k_spinlock *l) { return 0; }
static inline void k_spin_unlock(struct k_spinlock *l, k_spinlock_key_t k) {}
static inline void k_free(void *p) {}
#define K_THREAD_DEFINE(name, stack, fn, ...) \
  void (*const name##_entry)(void) = fn

typedef long atomic_t;
typedef long atomic_val_t;
#define ATOMIC_INIT(v) (v)
static inline long atomic_get(atomic_t *a) { return *a; }
static inline void atomic_set(atomic_t *a, long v) { *a = v; }
static inline void atomic_clear(atomic_t *a) { *a = 0; }
static inline void atomic_set_bit(atomic_t *a, int b) { *a |= 1L << b; }
static inline bool atomic_test_and_clear_bit(atomic_t *a, int b) {
  bool was = (*a >> b) & 1;
  *a &= ~(1L << b);
  return was;
}

#define LOG_MODULE_REGISTER(name) extern int log_unused
#define LOG_ERR(...) test_log("E", __VA_ARGS__)
#define LOG_WRN(...) test_log("W", __VA_ARGS__)
#define LOG_INF(...) test_log("I", __VA_ARGS__)
void test_log(const char *level, const char *fmt, ...);

/* ---- Bluetooth */
typedef struct {
  uint8_t type;
  uint8_t val[6];
} bt_addr_le_t;
static inline void bt_addr_le_copy(bt_addr_le_t *d, const bt_addr_le_t *s) {
  *d = *s;
}

struct net_buf_simple {
  const uint8_t *data;
  uint16_t len;
};
struct bt_data {
  uint8_t type;
  uint8_t data_len;
  const uint8_t *data;
};
#define BT_DATA_NAME_SHORTENED 0x08
#define BT_DATA_NAME_COMPLETE 0x09
void bt_data_parse(struct net_buf_simple *ad,
                   bool (*func)(struct bt_data *data, void *user_data),
                   void *user_data);
#define BT_GAP_ADV_TYPE_ADV_IND 0x00
#define BT_GAP_ADV_TYPE_ADV_NONCONN_IND 0x03
#define BT_GAP_ADV_TYPE_SCAN_RSP 0x04

struct bt_le_scan_param {
  int type, options, interval, window;
};
enum {
  BT_LE_SCAN_TYPE_ACTIVE,
  BT_LE_SCAN_OPT_NONE,
  BT_GAP_SCAN_FAST_INTERVAL,
  BT_GAP_SCAN_FAST_WINDOW
};
typedef void bt_le_scan_cb_t(const bt_addr_le_t *addr, int8_t rssi,
                             uint8_t type, struct net_buf_simple *ad);
int bt_le_scan_start(const struct bt_le_scan_param *p, bt_le_scan_cb_t *cb);
int bt_le_scan_stop(void);

struct bt_conn {
  int role;
};
struct bt_conn_info {
  int role;
};
#define BT_CONN_ROLE_CENTRAL 0
#define BT_CONN_ROLE_PERIPHERAL 1
int bt_conn_get_info(struct bt_conn *conn, struct bt_conn_info *info);
struct bt_le_conn_param {
  int unused;
};
typedef int bt_security_t;
enum bt_security_err {
  BT_SECURITY_ERR_SUCCESS,
  BT_SECURITY_ERR_PAIR_NOT_ALLOWED
};
struct bt_conn_pairing_feat {
  int unused;
};
struct bt_conn_auth_cb {
  enum bt_security_err (*pairing_accept)(
      struct bt_conn *conn, const struct bt_conn_pairing_feat *const feat);
};
int bt_conn_auth_cb_overlay(struct bt_conn *conn,
                            const struct bt_conn_auth_cb *cb);
struct bt_conn_cb {
  void (*connected)(struct bt_conn *conn, uint8_t err);
  void (*disconnected)(struct bt_conn *conn, uint8_t reason);
  bool (*le_param_req)(struct bt_conn *conn, struct bt_le_conn_param *param);
  void (*security_changed)(struct bt_conn *conn, bt_security_t level,
                           enum bt_security_err err);
};
#define BT_CONN_CB_DEFINE(name) static const struct bt_conn_cb name
#define BT_LE_CONN_PARAM(a, b, c, d) 0
#define BT_CONN_LE_CREATE_CONN 0
#define BT_HCI_ERR_REMOTE_USER_TERM_CONN 0x13
int bt_conn_le_create(const bt_addr_le_t *peer, int create, int param,
                      struct bt_conn **conn);
int bt_conn_disconnect(struct bt_conn *conn, uint8_t reason);
void bt_conn_unref(struct bt_conn *conn);

/* a UUID here is a number: the 16-bit ones, and QCAR's by its last byte */
struct bt_uuid {
  uint32_t id;
};
#define BT_UUID_DECLARE_16(v) (&(struct bt_uuid){(v)})
#define BT_UUID_DECLARE_128(v) (&(struct bt_uuid){(v)})
#define BT_UUID_128_ENCODE(a, b, c, d, e) (0x10000u + (uint32_t)((e) & 0xff))
#define BT_UUID_BAS_BATTERY_LEVEL BT_UUID_DECLARE_16(0x2a19)
static inline int bt_uuid_cmp(const struct bt_uuid *a, const struct bt_uuid *b) {
  return a->id != b->id;
}

enum { BT_GATT_ITER_STOP, BT_GATT_ITER_CONTINUE };
#define BT_ATT_FIRST_ATTRIBUTE_HANDLE 1
#define BT_ATT_LAST_ATTRIBUTE_HANDLE 0xffff
#define BT_GATT_DISCOVER_CHARACTERISTIC 1
#define BT_GATT_CHRC_WRITE_WITHOUT_RESP 0x04
#define BT_GATT_CHRC_WRITE 0x08
struct bt_gatt_attr {
  void *user_data;
};
struct bt_gatt_chrc {
  const struct bt_uuid *uuid;
  uint16_t value_handle;
  uint8_t properties;
};
struct bt_gatt_discover_params {
  uint8_t (*func)(struct bt_conn *conn, const struct bt_gatt_attr *attr,
                  struct bt_gatt_discover_params *params);
  uint16_t start_handle, end_handle;
  uint8_t type;
};
int bt_gatt_discover(struct bt_conn *conn, struct bt_gatt_discover_params *p);
#define BT_GATT_CCC_NOTIFY 1
#define BT_GATT_AUTO_DISCOVER_CCC_HANDLE 0
#define BT_GATT_SUBSCRIBE_FLAG_VOLATILE 0
struct bt_gatt_subscribe_params {
  uint8_t (*notify)(struct bt_conn *conn, struct bt_gatt_subscribe_params *p,
                    const void *data, uint16_t len);
  uint16_t value, value_handle, ccc_handle, end_handle;
  struct bt_gatt_discover_params *disc_params;
  atomic_t flags[1];
};
int bt_gatt_subscribe(struct bt_conn *conn, struct bt_gatt_subscribe_params *p);
struct bt_gatt_read_params {
  uint8_t (*func)(struct bt_conn *conn, uint8_t err,
                  struct bt_gatt_read_params *p, const void *data,
                  uint16_t len);
  size_t handle_count;
  struct {
    uint16_t handle;
  } single;
};
int bt_gatt_read(struct bt_conn *conn, struct bt_gatt_read_params *p);
int bt_gatt_write_without_response_cb(struct bt_conn *conn, uint16_t handle,
                                      const void *data, uint16_t len, bool sign,
                                      void (*func)(struct bt_conn *, void *),
                                      void *user_data);
struct bt_gatt_write_params {
  void (*func)(struct bt_conn *conn, uint8_t err,
               struct bt_gatt_write_params *p);
  uint16_t handle;
  const void *data;
  uint16_t length;
};
int bt_gatt_write(struct bt_conn *conn, struct bt_gatt_write_params *p);

/* ---- PSA: Trezor's AES behind it */
typedef int psa_status_t;
typedef int psa_key_id_t;
typedef int psa_key_attributes_t;
#define PSA_SUCCESS 0
#define PSA_KEY_ATTRIBUTES_INIT 0
enum { PSA_KEY_TYPE_AES, PSA_ALG_ECB_NO_PADDING };
enum { PSA_KEY_USAGE_ENCRYPT = 1, PSA_KEY_USAGE_DECRYPT = 2 };
#define psa_set_key_type(a, v) (void)(a)
#define psa_set_key_bits(a, v) (void)(a)
#define psa_set_key_algorithm(a, v) (void)(a)
#define psa_set_key_usage_flags(a, v) (void)(a)
static inline psa_status_t psa_crypto_init(void) { return PSA_SUCCESS; }
psa_status_t psa_import_key(const psa_key_attributes_t *a, const uint8_t *key,
                            size_t len, psa_key_id_t *id);
psa_status_t psa_cipher_encrypt(psa_key_id_t id, int alg, const uint8_t *in,
                                size_t in_len, uint8_t *out, size_t size,
                                size_t *len);
psa_status_t psa_cipher_decrypt(psa_key_id_t id, int alg, const uint8_t *in,
                                size_t in_len, uint8_t *out, size_t size,
                                size_t *len);

/* ---- the link to the MCU */
#define NRF_SERVICE_CAR 5
typedef struct {
  uint8_t data[254];
  uint16_t len;
} trz_packet_t;
trz_packet_t *trz_comm_poll_car(k_timeout_t timeout);
bool trz_comm_send_msg(int service, const uint8_t *data, uint32_t len);
