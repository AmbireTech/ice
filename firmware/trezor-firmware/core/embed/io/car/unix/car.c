/*
 * Ambire boards, [ambire_car]: the emulator's car is a file. Its first
 * character is the state (car_state_t, '3' ready), then the charge in three
 * digits and the car's name: "3087SL-296 GTB". No file, still searching. The
 * controls held now are written, as two hex digits, to a second file.
 */

#include <stdio.h>
#include <string.h>

#include <io/car.h>

static void note(const char *what) {
  FILE *f = fopen("/tmp/ambire_car_controls", "w");
  if (f == NULL) {
    perror("/tmp/ambire_car_controls");
    return;
  }
  fputs(what, f);
  fclose(f);
}

void car_drive(uint32_t controls) {
  char hex[9];
  snprintf(hex, sizeof(hex), "%02x", (unsigned)controls);
  note(hex);
}

void car_stop(void) { note("stopped"); }

void car_get_status(car_status_t *status) {
  memset(status, 0, sizeof(*status));
  status->state = CAR_SEARCHING;
  status->battery = CAR_BATTERY_UNKNOWN;

  FILE *f = fopen("/tmp/ambire_car", "r");
  if (f == NULL) {
    return;
  }
  char line[4 + CAR_NAME_SIZE] = {0};
  size_t n = fread(line, 1, sizeof(line) - 1, f);
  fclose(f);
  if (n < 4) {
    return;
  }
  status->state = (uint32_t)(line[0] - '0');
  uint32_t charge = (uint32_t)((line[1] - '0') * 100 + (line[2] - '0') * 10 +
                               (line[3] - '0'));
  status->battery = charge <= 100 ? charge : CAR_BATTERY_UNKNOWN;
  strncpy(status->name, &line[4], CAR_NAME_SIZE - 1);
}
