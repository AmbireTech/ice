#!/usr/bin/env bash
# Host test of the radio's car driver (no hardware, no SDK): car.c against small
# stand-ins for Zephyr's Bluetooth, with a clock the test turns. Its frames are
# compared with those recorded from Shell's own app.
#   firmware/radio/cartest/run.sh
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
fw="$here/../../trezor-firmware"
app="$fw/nordic/trezor/trezor-ble/src"
build="$here/../out/cartest"
mkdir -p "$build/zephyr/bluetooth" "$build/zephyr/sys" "$build/zephyr/logging" "$build/psa" "$build/trz_comm"
for h in zephyr/kernel zephyr/bluetooth/{bluetooth,conn,gatt,hci,uuid} zephyr/logging/log zephyr/sys/atomic psa/crypto trz_comm/trz_comm; do
  echo '#include "zstub.h"' > "$build/$h.h"
done

aes=()
for f in aescrypt aeskey aestab aes_modes; do
  "${CC:-cc}" -c -w -DAES_128 -I"$fw/crypto/aes" "$fw/crypto/aes/$f.c" -o "$build/$f.o"
  aes+=("$build/$f.o")
done
"${CC:-cc}" -std=gnu11 -Wall -Wextra -Wno-unused-parameter -Wno-unused-function -DAES_128 \
  -fsanitize=address,undefined \
  -I"$here/stub" -I"$build" -I"$app/ble" -I"$fw/crypto/aes" \
  "$here/test_car.c" "${aes[@]}" -o "$build/test_car"
"$build/test_car"
