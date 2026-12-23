//! Ambire boards, [ambire_car]: a Shell Bluetooth car, driven by the radio
//! (io/car.h)

use super::ffi;

pub const FORWARD: u32 = ffi::CAR_FORWARD;
pub const BACK: u32 = ffi::CAR_BACK;
pub const LEFT: u32 = ffi::CAR_LEFT;
pub const RIGHT: u32 = ffi::CAR_RIGHT;
pub const LIGHTS: u32 = ffi::CAR_LIGHTS;
pub const TURBO: u32 = ffi::CAR_TURBO;

#[derive(Clone, Copy, PartialEq)]
pub enum State {
    Searching,
    Connecting,
    Ready,
    Unsupported,
    NoRadio,
    /// The radio's firmware is from before the cars
    OldRadio,
    BluetoothOff,
}

#[derive(Clone, Copy, PartialEq)]
pub struct Status {
    pub state: State,
    /// 0 to 100, once the car has told
    pub battery: Option<u8>,
    name: [u8; ffi::CAR_NAME_SIZE as usize],
}

impl Status {
    /// Before the first answer
    pub const fn searching() -> Self {
        Self {
            state: State::Searching,
            battery: None,
            name: [0; ffi::CAR_NAME_SIZE as usize],
        }
    }

    /// What the car calls itself
    pub fn name(&self) -> &str {
        let len = self.name.iter().position(|&c| c == 0).unwrap_or(0);
        // the driver passes on printable ASCII only
        core::str::from_utf8(&self.name[..len]).unwrap_or("")
    }
}

/// Holds the car at these controls until the next call; the first one starts
/// the search. Without calls the radio stops the car and lets it go
pub fn drive(controls: u32) {
    unsafe { ffi::car_drive(controls) }
}

/// Stops the car and lets it go
pub fn stop() {
    unsafe { ffi::car_stop() }
}

pub fn status() -> Status {
    let mut s = ffi::car_status_t {
        state: 0,
        battery: 0,
        name: [0; ffi::CAR_NAME_SIZE as usize],
    };
    // SAFETY: the driver fills in the whole struct
    unsafe { ffi::car_get_status(&mut s) };
    Status {
        // the enum is a byte on the device, a word in the emulator
        state: match s.state as ffi::car_state_t {
            ffi::car_state_t_CAR_CONNECTING => State::Connecting,
            ffi::car_state_t_CAR_READY => State::Ready,
            ffi::car_state_t_CAR_UNSUPPORTED => State::Unsupported,
            ffi::car_state_t_CAR_NO_RADIO => State::NoRadio,
            ffi::car_state_t_CAR_OLD_RADIO => State::OldRadio,
            ffi::car_state_t_CAR_BT_OFF => State::BluetoothOff,
            _ => State::Searching,
        },
        battery: (s.battery <= 100).then_some(s.battery as u8),
        name: s.name.map(|c| c as u8),
    }
}
