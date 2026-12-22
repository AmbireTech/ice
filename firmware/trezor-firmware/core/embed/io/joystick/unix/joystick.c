/*
 * Ambire boards, [ambire_joystick]: the emulator's joystick is a file. Its
 * first character says what is pressed: '@' plus the JOYSTICK_* bits ('@'
 * nothing, 'A' contact A, 'P' the centre). No file, nothing pressed.
 */

#include <stdio.h>

#include <io/joystick.h>

uint32_t joystick_read(void) {
  FILE *f = fopen("/tmp/ambire_joystick", "r");
  if (f == NULL) {
    return 0;
  }
  int c = fgetc(f);
  fclose(f);
  return c < '@' ? 0 : (uint32_t)(c - '@') & JOYSTICK_CONTACTS;
}
