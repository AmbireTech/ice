//! Ambire boards, [ambire_car]: the RC car game, a remote control for Shell's
//! Bluetooth cars. The joystick drives; a press stops the car and offers the
//! lights, turbo and the way out. The radio finds the car and talks to it
//! (io/car.h); what to do until it has one is ambire_home.rs' page.

use super::ambire_night::{self as night, Face, Icon, HEAT, INK, SKY};
use crate::trezorhal::car::{self, State, Status};
use crate::ui::display::accent;
use crate::ui::geometry::{Offset, Point, Rect};
use crate::ui::shape::Canvas;

/// The middle of the four arrows
const PAD: Point = Point::new(120, 142);
/// From the middle to an arrow's tip
const REACH: i16 = 66;
const ARROW: i16 = 24;

const KEY_Y: i16 = 226;
const KEY_W: i16 = 108;
const KEY_H: i16 = 54;

pub struct Car {
    status: Status,
    /// The directions held: car::FORWARD, ...
    held: u32,
    lights: bool,
    turbo: bool,
    /// Stopped by a press, its choices shown
    paused: bool,
}

impl Car {
    pub fn new() -> Self {
        Self {
            status: Status::searching(),
            held: 0,
            lights: false,
            turbo: false,
            paused: false,
        }
    }

    pub fn start(&mut self) {
        *self = Self::new();
    }

    /// Sends what is held; true when there is something new to show
    pub fn tick(&mut self, held: u32) -> bool {
        let mut controls = if self.paused { 0 } else { held };
        controls |= if self.lights { car::LIGHTS } else { 0 };
        controls |= if self.turbo { car::TURBO } else { 0 };
        car::drive(controls);

        let status = car::status();
        let news = status != self.status || held != self.held;
        self.status = status;
        self.held = held;
        // a car found again is ready to go
        self.paused &= self.ready();
        news
    }

    pub fn state(&self) -> State {
        self.status.state
    }

    pub fn ready(&self) -> bool {
        self.status.state == State::Ready
    }

    pub fn paused(&self) -> bool {
        self.paused
    }

    pub fn toggle_pause(&mut self) {
        self.paused = !self.paused;
    }

    pub fn toggle_lights(&mut self) {
        self.lights = !self.lights;
    }

    pub fn toggle_turbo(&mut self) {
        self.turbo = !self.turbo;
    }

    /// The two keys under the arrows: lights, turbo
    pub fn key_at(p: Point) -> Option<usize> {
        (0..2).find(|&i| key_rect(i).contains(p))
    }

    pub fn paint(&self, cv: &mut dyn Canvas) {
        night::text(cv, Face::Text, "x  RC car", 8, 17, INK);
        if let Some(charge) = self.status.battery {
            let mut buf = [0u8; 5];
            let charge_c = if charge <= 15 { HEAT } else { accent::now().text };
            let x = 232 - night::text_width(Face::Text, "%");
            night::text(cv, Face::Text, "%", x, 17, charge_c);
            let s = super::ambire_home::number(charge as u32, &mut buf);
            night::text(cv, Face::Text, s, x - night::text_width(Face::Text, s), 17, charge_c);
        }
        night::text_lit(cv, Face::Name, night::fit(Face::Name, self.status.name(), 228), 120, 50, INK);

        if self.paused {
            for (i, (key, does)) in
                [("Up", "lights"), ("Right", "turbo"), ("Left", "quit")].into_iter().enumerate()
            {
                let y = 120 + 32 * i as i16;
                let x = 112 - night::text_width(Face::Name, key);
                night::text(cv, Face::Name, key, x, y, accent::now().text);
                night::text(cv, Face::Name, does, 128, y, INK);
            }
        } else {
            for (bit, dx, dy) in
                [(car::FORWARD, 0, -1), (car::BACK, 0, 1), (car::LEFT, -1, 0), (car::RIGHT, 1, 0)]
            {
                arrow(cv, dx, dy, self.held & bit != 0);
            }
            night::draw_icon(cv, Icon::Car, PAD.x, PAD.y, 1, 255);
        }

        for (i, (name, on)) in [("Lights", self.lights), ("Turbo", self.turbo)].into_iter().enumerate() {
            let r = key_rect(i);
            night::tile(cv, r.x0, r.y0, r.width(), r.height(), on);
            night::text_lit(cv, Face::Name, name, r.center().x, r.y0 + 25, INK);
            let (s, c) = if on { ("On", INK) } else { ("Off", SKY) };
            night::text_lit(cv, Face::Text, s, r.center().x, r.y0 + 44, c);
        }
    }

    pub fn soft_key(&self) -> &'static str {
        if self.paused {
            "Press: drive   Left: quit"
        } else {
            "Press: stop"
        }
    }
}

fn key_rect(i: usize) -> Rect {
    Rect::from_top_left_and_size(Point::new(8 + i as i16 * (KEY_W + 8), KEY_Y), Offset::new(KEY_W, KEY_H))
}

/// One of the four arrows round the car, pointing away from it
fn arrow(cv: &mut dyn Canvas, dx: i16, dy: i16, on: bool) {
    let (c, a) = if on { (accent::now().main, 255) } else { (INK, 70) };
    for i in 0..ARROW {
        // from the tip inwards, wider line by line
        let (at, half) = (REACH - i, i);
        let (x, y) = (PAD.x + dx * at, PAD.y + dy * at);
        if dx == 0 {
            night::fill(cv, x - half, y, 2 * half + 1, 1, c, a);
        } else {
            night::fill(cv, x, y - half, 1, 2 * half + 1, c, a);
        }
    }
}
