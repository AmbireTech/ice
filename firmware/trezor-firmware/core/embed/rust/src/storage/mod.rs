#![allow(dead_code)]

use crate::trezorhal::storage::{self, StorageResult};

pub const HOMESCREEN_MAX_SIZE: usize = 16384;

const STORAGE_VERSION_01: u8 = 1;
const STORAGE_VERSION_02: u8 = 2;
const STORAGE_VERSION_CURRENT: u8 = STORAGE_VERSION_02;

const FLAG_PUBLIC: u16 = 0x8000;
const FLAG_WRITE: u16 = 0xC000;
const APP_DEVICE: u16 = 0x0100;

const DEVICE_ID: u16 = FLAG_PUBLIC | APP_DEVICE;
const VERSION: u16 = APP_DEVICE | 0x0001;
const MNEMONIC_SECRET: u16 = APP_DEVICE | 0x0002;
// NOTE: 0x03 key was used in the past for LANGUAGE. Not used anymore.
const LABEL: u16 = FLAG_PUBLIC | APP_DEVICE | 0x0004;
const USE_PASSPHRASE: u16 = APP_DEVICE | 0x0005;
const HOMESCREEN: u16 = FLAG_PUBLIC | APP_DEVICE | 0x0006;
const NEEDS_BACKUP: u16 = APP_DEVICE | 0x0007;
const FLAGS: u16 = APP_DEVICE | 0x0008;
const U2F_COUNTER_PRIVATE: u16 = APP_DEVICE | 0x0009;
const U2F_COUNTER: u16 = FLAG_PUBLIC | APP_DEVICE | 0x0009;
const PASSPHRASE_ALWAYS_ON_DEVICE: u16 = APP_DEVICE | 0x000A;
const UNFINISHED_BACKUP: u16 = APP_DEVICE | 0x000B;
const AUTOLOCK_DELAY_MS: u16 = APP_DEVICE | 0x000C;
const NO_BACKUP: u16 = APP_DEVICE | 0x000D;
const BACKUP_TYPE: u16 = APP_DEVICE | 0x000E;
const ROTATION: u16 = FLAG_PUBLIC | APP_DEVICE | 0x000F;
const SLIP39_IDENTIFIER: u16 = APP_DEVICE | 0x0010;
const SLIP39_ITERATION_EXPONENT: u16 = APP_DEVICE | 0x0011;
const SD_SALT_AUTH_KEY: u16 = FLAG_PUBLIC | APP_DEVICE | 0x0012;
const INITIALIZED: u16 = FLAG_PUBLIC | APP_DEVICE | 0x0013;
const SAFETY_CHECK_LEVEL: u16 = APP_DEVICE | 0x0014;
const EXPERIMENTAL_FEATURES: u16 = APP_DEVICE | 0x0015;
const HIDE_PASSPHRASE_FROM_HOST: u16 = APP_DEVICE | 0x0016;
const SLIP39_EXTENDABLE: u16 = APP_DEVICE | 0x0017;
const BRIGHTNESS: u16 = FLAG_PUBLIC | APP_DEVICE | 0x0019;
// Ambire: keys from 0x70 up, clear of upstream's. Public: the PIN pad reads it
// while the device is locked; it can be written only when unlocked.
const AMBIRE_PIN_PAD_IN_ORDER: u16 = FLAG_PUBLIC | APP_DEVICE | 0x0070;
// Public: the lock screen has the colours too
const AMBIRE_ACCENT: u16 = FLAG_PUBLIC | APP_DEVICE | 0x0071;

pub fn get_avatar_len() -> StorageResult<usize> {
    storage::get_length(HOMESCREEN)
}

pub fn load_avatar(dest: &mut [u8]) -> StorageResult<()> {
    let dest_len = dest.len();
    let result = storage::get(HOMESCREEN, dest)?;
    ensure!(dest_len == result.len(), "Internal error in load_avatar");
    Ok(())
}

pub fn get_brightness() -> StorageResult<u8> {
    let mut dest: [u8; 1] = [0; 1];
    let res = storage::get(BRIGHTNESS, &mut dest);
    match res {
        Ok(_) => Ok(dest[0]),
        Err(e) => Err(e),
    }
}

pub fn set_brightness(value: u8) -> StorageResult<()> {
    let value = [value];
    storage::set(BRIGHTNESS, &value)
}

/// Ambire: whether the PIN pad's digits are shuffled (the default) or in order
pub fn get_pin_scramble() -> bool {
    let mut dest: [u8; 1] = [0; 1];
    !matches!(storage::get(AMBIRE_PIN_PAD_IN_ORDER, &mut dest), Ok([1]))
}

pub fn set_pin_scramble(scramble: bool) -> StorageResult<()> {
    storage::set(AMBIRE_PIN_PAD_IN_ORDER, &[!scramble as u8])
}

/// Ambire: the accent colour's number in display/accent.rs, 0 when never set
pub fn get_accent() -> usize {
    let mut dest: [u8; 1] = [0; 1];
    match storage::get(AMBIRE_ACCENT, &mut dest) {
        Ok(_) => dest[0].into(),
        Err(_) => 0, // never set, as for the PIN pad above
    }
}

pub fn set_accent(accent: usize) -> StorageResult<()> {
    storage::set(AMBIRE_ACCENT, &[accent as u8])
}
