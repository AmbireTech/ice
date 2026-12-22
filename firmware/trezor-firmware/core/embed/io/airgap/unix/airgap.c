// Ambire boards, [ambire_airgap]: the emulator's switch is a file, on AIR
// when its first character is '1'
#include <stdio.h>

#include <io/airgap.h>

bool airgap_engaged(void) {
  FILE *f = fopen("/tmp/ambire_airgap", "r");
  if (f == NULL) {
    return false;
  }
  int c = fgetc(f);
  fclose(f);
  return c == '1';
}
