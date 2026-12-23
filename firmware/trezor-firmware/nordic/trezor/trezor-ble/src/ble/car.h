/*
 * Ambire boards (CONFIG_AMBIRE_CAR): driving a Shell Bluetooth car. The radio
 * is the central on that link, the only one it opens itself.
 */

#pragma once

#include <stdbool.h>

#include <zephyr/bluetooth/conn.h>

/* True for the link to a car. The wallet's code (connection.c, pairing.c)
 * leaves it alone: its links are those a host opened to us. */
static inline bool car_is_link(struct bt_conn *conn) {
#ifdef CONFIG_AMBIRE_CAR
  struct bt_conn_info info;
  return bt_conn_get_info(conn, &info) == 0 &&
         info.role == BT_CONN_ROLE_CENTRAL;
#else
  (void)conn;
  return false;
#endif
}
