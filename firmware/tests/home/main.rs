//! Runs the firmware's own home screen (ambire_home.rs, ambire_night.rs) on the
//! computer: drives it with the joystick, the airgap switch and touches, checks
//! where it lands and writes every screen as a PPM. The firmware's modules it
//! uses are replaced by the small stand-ins below. Run with run.sh.
#![allow(dead_code, unexpected_cfgs)]

extern crate self as sys;
extern crate self as without_alloc;

#[path = "../../trezor-firmware/core/embed/rust/src/ui/layout_delizia/component/ambire_home.rs"]
mod ambire_home;
#[path = "../../trezor-firmware/core/embed/rust/src/ui/layout_delizia/component/ambire_night.rs"]
mod ambire_night;

// ---- sys, without_alloc
pub mod time {
    use std::sync::atomic::{AtomicU32, Ordering::Relaxed};
    pub static NOW: AtomicU32 = AtomicU32::new(5000);
    #[derive(Clone, Copy)]
    pub struct Duration(u32);
    impl Duration {
        pub fn from_millis(ms: u32) -> Self { Self(ms) }
        pub fn to_millis(self) -> u32 { self.0 }
    }
    #[derive(Clone, Copy)]
    pub struct Instant(u32);
    impl Instant {
        pub fn now() -> Self { Self(NOW.load(Relaxed)) }
        pub fn saturating_duration_since(self, o: Self) -> Duration { Duration(self.0.saturating_sub(o.0)) }
    }
    pub fn ticks_us() -> u64 { NOW.load(Relaxed) as u64 * 1000 }
}
pub mod alloc {
    pub struct Slot<'a, T> { pub uninit: Uninit<'a, T> }
    pub struct Uninit<'a, T>(std::marker::PhantomData<&'a mut T>);
    impl<'a, T> Uninit<'a, T> {
        pub fn init(self, v: T) -> &'a mut T { Box::leak(Box::new(v)) }
    }
    pub trait LocalAllocLeakExt<'a> {
        fn alloc_t<T>(&'a self) -> Option<Slot<'a, T>>;
    }
}

// ---- the firmware's crate
mod io {
    pub struct BinaryData<'a>(pub &'a [u8]);
    impl<'a> From<&'a [u8]> for BinaryData<'a> {
        fn from(d: &'a [u8]) -> Self { Self(d) }
    }
}
mod storage {
    use std::sync::atomic::{AtomicBool, Ordering::Relaxed};
    static SCRAMBLE: AtomicBool = AtomicBool::new(true);
    pub fn get_pin_scramble() -> bool { SCRAMBLE.load(Relaxed) }
    pub fn set_pin_scramble(v: bool) -> Result<(), ()> { SCRAMBLE.store(v, Relaxed); Ok(()) }
}
mod strutil {
    #[derive(Clone, Copy)]
    pub struct TString<'a>(pub &'a str);
    impl TString<'_> {
        pub fn map<F, T>(&self, f: F) -> T where F: for<'a> FnOnce(&'a str) -> T { f(self.0) }
    }
}
mod trezorhal {
    pub mod joystick {
        use std::sync::atomic::{AtomicU32, Ordering::Relaxed};
        pub static HELD: AtomicU32 = AtomicU32::new(0);
        pub const A: u32 = 1;
        pub const B: u32 = 2;
        pub const C: u32 = 4;
        pub const D: u32 = 8;
        pub const CENTER: u32 = 16;
        pub const CONTACTS: u32 = 31;
        pub fn read() -> u32 { HELD.load(Relaxed) }
    }
    pub mod airgap {
        use std::sync::atomic::{AtomicBool, Ordering::Relaxed};
        pub static AIR: AtomicBool = AtomicBool::new(false);
        pub fn engaged() -> bool { AIR.load(Relaxed) }
    }
    /// The system's zlib behind the firmware's interface, same 1 KB window
    pub mod uzlib {
        use std::ffi::{c_char, c_int, c_uint, c_ulong, c_void};
        pub const UZLIB_WINDOW_SIZE: usize = 1 << 10;
        #[repr(C)]
        struct ZStream {
            next_in: *const u8, avail_in: c_uint, total_in: c_ulong,
            next_out: *mut u8, avail_out: c_uint, total_out: c_ulong,
            msg: *const c_char, state: *mut c_void,
            zalloc: *const c_void, zfree: *const c_void, opaque: *mut c_void,
            data_type: c_int, adler: c_ulong, reserved: c_ulong,
        }
        #[link(name = "z")]
        extern "C" {
            fn inflateInit2_(s: *mut ZStream, bits: c_int, v: *const c_char, size: c_int) -> c_int;
            fn inflate(s: *mut ZStream, flush: c_int) -> c_int;
            fn inflateEnd(s: *mut ZStream) -> c_int;
        }
        pub struct ZlibInflate<'a>(Box<ZStream>, std::marker::PhantomData<&'a u8>);
        impl<'a> ZlibInflate<'a> {
            pub fn new(d: crate::io::BinaryData<'a>, at: usize, _w: &'a mut [u8; UZLIB_WINDOW_SIZE]) -> Self {
                let mut s: Box<ZStream> = Box::new(unsafe { std::mem::zeroed() });
                s.next_in = d.0[at..].as_ptr();
                s.avail_in = d.0[at..].len() as c_uint;
                let size = std::mem::size_of::<ZStream>() as c_int;
                let rc = unsafe { inflateInit2_(&mut *s, -10, c"1.2.11".as_ptr(), size) };
                assert_eq!(rc, 0, "inflateInit2");
                Self(s, std::marker::PhantomData)
            }
            pub fn read(&mut self, dest: &mut [u8]) -> Result<bool, ()> {
                self.0.next_out = dest.as_mut_ptr();
                self.0.avail_out = dest.len() as c_uint;
                let rc = unsafe { inflate(&mut *self.0, 0) };
                assert!((rc == 0 || rc == 1) && self.0.avail_out == 0, "artwork does not inflate: {rc}");
                Ok(rc == 1)
            }
        }
        impl Drop for ZlibInflate<'_> {
            fn drop(&mut self) { unsafe { inflateEnd(&mut *self.0) }; }
        }
    }
}
mod ui {
    pub mod display {
        #[derive(Clone, Copy)]
        pub struct Color(pub u16);
        impl Color {
            pub const fn rgb(r: u8, g: u8, b: u8) -> Self {
                Self((r as u16 & 0xf8) << 8 | (g as u16 & 0xfc) << 3 | (b as u16 & 0xf8) >> 3)
            }
            pub const fn from_u16(v: u16) -> Self { Self(v) }
            pub const fn r(self) -> u8 { (self.0 >> 8) as u8 & 0xf8 }
            pub const fn g(self) -> u8 { (self.0 >> 3) as u8 & 0xfc }
            pub const fn b(self) -> u8 { (self.0 << 3) as u8 & 0xf8 }
            /// color.rs's blend, its rounding included
            pub fn blend(self, f: Color, a: u8) -> Color {
                let m = |f: u8, b: u8| ((f as u16 * a as u16 + b as u16 * (255 - a) as u16) / 255) as u8;
                Color::rgb(m(f.r(), self.r()), m(f.g(), self.g()), m(f.b(), self.b()))
            }
        }
    }
    pub mod geometry {
        #[derive(Clone, Copy, Debug)]
        pub struct Offset { pub x: i16, pub y: i16 }
        impl Offset { pub const fn new(x: i16, y: i16) -> Self { Self { x, y } } }
        #[derive(Clone, Copy, Debug)]
        pub struct Point { pub x: i16, pub y: i16 }
        impl Point { pub const fn new(x: i16, y: i16) -> Self { Self { x, y } } }
        #[derive(Clone, Copy, Debug)]
        pub struct Rect { pub x0: i16, pub y0: i16, pub x1: i16, pub y1: i16 }
        impl Rect {
            pub fn from_top_left_and_size(p: Point, s: Offset) -> Self {
                Self { x0: p.x, y0: p.y, x1: p.x + s.x, y1: p.y + s.y }
            }
            pub fn from_size(s: Offset) -> Self { Self::from_top_left_and_size(Point::new(0, 0), s) }
            pub fn width(&self) -> i16 { self.x1 - self.x0 }
            pub fn height(&self) -> i16 { self.y1 - self.y0 }
            pub fn contains(&self, p: Point) -> bool { p.x >= self.x0 && p.x < self.x1 && p.y >= self.y0 && p.y < self.y1 }
        }
    }
    pub mod shape {
        use super::{display::Color, geometry::{Point, Rect}};
        pub trait Canvas {
            fn fill_rect(&mut self, r: Rect, c: Color, a: u8);
            fn blend_pixel(&mut self, p: Point, c: Color, a: u8);
        }
        #[derive(Clone)]
        pub struct Rgb565Canvas { pub px: Vec<u16>, pub drawn: u32 }
        impl Rgb565Canvas {
            pub fn new() -> Self { Self { px: vec![0; 240 * 320], drawn: 0 } }
            pub fn draw_pixel(&mut self, p: Point, c: Color) { self.px[p.y as usize * 240 + p.x as usize] = c.0; }
        }
        impl Canvas for Rgb565Canvas {
            fn fill_rect(&mut self, r: Rect, c: Color, a: u8) {
                for y in r.y0.max(0)..r.y1.min(320) { for x in r.x0.max(0)..r.x1.min(240) {
                    let p = &mut self.px[y as usize * 240 + x as usize];
                    *p = Color(*p).blend(c, a).0;
                } }
            }
            fn blend_pixel(&mut self, p: Point, c: Color, a: u8) {
                self.drawn += 1;
                if p.x >= 0 && p.x < 240 && p.y >= 0 && p.y < 320 {
                    let px = &mut self.px[p.y as usize * 240 + p.x as usize];
                    *px = Color(*px).blend(c, a).0;
                }
            }
        }
        pub struct DrawingCache<'a>(pub std::marker::PhantomData<&'a u8>);
        pub trait Shape<'s> {
            fn bounds(&self) -> Rect;
            fn draw(&mut self, canvas: &mut dyn Canvas, cache: &DrawingCache<'s>);
            fn cleanup(&mut self, cache: &DrawingCache<'s>);
        }
        pub trait ShapeClone<'s> {
            fn clone_at_bump<T>(self, bump: &'s T) -> Option<&'s mut dyn Shape<'s>>
            where T: without_alloc::alloc::LocalAllocLeakExt<'s>;
        }
        pub trait Renderer<'a> {
            fn render_shape<S: Shape<'a> + ShapeClone<'a>>(&mut self, shape: S);
        }
        impl<'a> Renderer<'a> for Rgb565Canvas {
            fn render_shape<S: Shape<'a> + ShapeClone<'a>>(&mut self, mut s: S) {
                s.draw(self, &DrawingCache(std::marker::PhantomData));
            }
        }
    }
    pub mod event {
        use super::geometry::Point;
        #[derive(Clone, Copy)]
        pub enum TouchEvent { TouchStart(Point), TouchEnd(Point) }
    }
    pub mod component {
        #[derive(Clone, Copy)]
        pub enum Event { Attach(()), Timer(()), Touch(super::event::TouchEvent) }
        #[derive(Default)]
        pub struct EventCtx { pub painted: bool }
        impl EventCtx { pub fn request_paint(&mut self) { self.painted = true; } }
        pub struct Timer;
        impl Timer {
            pub const fn new() -> Self { Self }
            pub fn start(&mut self, _: &mut EventCtx, _: sys::time::Duration) {}
            pub fn expire(&mut self, e: Event) -> bool { matches!(e, Event::Timer(_)) }
        }
    }
    pub mod notification {
        #[derive(Clone)]
        pub struct Notification { pub text: crate::strutil::TString<'static>, pub level: NotificationLevel }
        #[derive(Clone, Copy)]
        pub enum NotificationLevel { Alert, Warning, Info, Success }
    }
}

// ---- the test
use ambire_home::{Home, HomeAction};
use std::sync::atomic::Ordering::Relaxed;
use strutil::TString;
use trezorhal::{airgap::AIR, joystick::*};
use ui::{component::{Event, EventCtx}, event::TouchEvent, geometry::Point, notification::*, shape::Rgb565Canvas};

const UP: u32 = B;
const DOWN: u32 = C;
const LEFT: u32 = A;
const RIGHT: u32 = D;

struct Device { home: Home, wall: Rgb565Canvas, ctx: EventCtx, dir: String }

impl Device {
    fn new(dir: &str, note: Option<Notification>, locked: bool, lockable: bool) -> Self {
        let mut wall = Rgb565Canvas::new();
        ambire_home::paint_wallpaper(&mut wall);
        let mut d = Self { home: Home::new(TString("Ambire Ice"), note, locked, lockable), wall, ctx: EventCtx::default(), dir: dir.into() };
        d.home.event(&mut d.ctx, Event::Attach(()));
        d.wait(50);
        d
    }
    fn wait(&mut self, ms: u32) -> Option<HomeAction> {
        let mut action = None;
        for _ in 0..ms / 25 {
            sys::time::NOW.fetch_add(25, Relaxed);
            action = action.or(self.home.event(&mut self.ctx, Event::Timer(())));
        }
        action
    }
    fn press(&mut self, key: u32) -> Option<HomeAction> {
        HELD.store(key, Relaxed);
        let a = self.wait(50);
        HELD.store(0, Relaxed);
        a.or(self.wait(50))
    }
    fn tap(&mut self, x: i16, y: i16) -> Option<HomeAction> {
        self.home.event(&mut self.ctx, Event::Touch(TouchEvent::TouchStart(Point::new(x, y))));
        self.home.event(&mut self.ctx, Event::Touch(TouchEvent::TouchEnd(Point::new(x, y))))
    }
    fn frame(&self) -> Rgb565Canvas {
        let mut c = self.wall.clone();
        self.home.render(&mut c);
        c
    }
    fn shot(&self, name: &str) -> Vec<u16> {
        let c = self.frame();
        let mut out = b"P6 240 320 255\n".to_vec();
        for p in &c.px {
            let (r, g, b) = (p >> 11, p >> 5 & 63, p & 31);
            out.extend([(r * 255 / 31) as u8, (g * 255 / 63) as u8, (b * 255 / 31) as u8]);
        }
        std::fs::write(format!("{}/{name}.ppm", self.dir), out).unwrap();
        println!("{name}: {} pixels blended", c.drawn);
        c.px
    }
}

fn main() {
    let dir = std::env::args().nth(1).expect("usage: home <output folder>");
    // off AIR
    let mut d = Device::new(&dir, None, false, true);
    let bt = d.shot("01-bluetooth");
    assert!(matches!(d.press(CENTER), Some(HomeAction::Bluetooth)));
    d.press(LEFT);
    d.shot("02-wallet");
    assert!(d.press(CENTER).is_none());
    d.shot("03-wallet-dialog");
    d.press(CENTER); // closes it
    d.press(LEFT); // wraps to Air-gap, off here
    d.shot("04-airgap-off");
    assert!(d.press(CENTER).is_none());
    d.shot("05-airgap-dialog");
    d.wait(2500); // closes by itself
    d.press(DOWN);
    d.shot("06-switch");
    // on AIR
    AIR.store(true, Relaxed);
    d.wait(50);
    d.shot("07-switch-air");
    d.press(UP);
    d.shot("08-airgap-live");
    assert!(matches!(d.press(CENTER), Some(HomeAction::Airgap)));
    AIR.store(false, Relaxed);
    d.wait(50);
    // settings
    assert!(d.tap(120, 160).is_none());
    d.shot("09-settings");
    assert!(matches!(d.press(CENTER), Some(HomeAction::Lock)));
    d.press(DOWN);
    let on = d.shot("10-scramble-on");
    d.press(CENTER);
    assert!(!storage::get_pin_scramble() && on != d.shot("11-scramble-off"));
    d.tap(120, 100);
    assert!(storage::get_pin_scramble(), "a tap on the second row toggles it back");
    d.press(LEFT);
    d.press(UP);
    d.wait(50);
    // games
    d.tap(40, 160);
    d.shot("12-games-maze");
    d.press(CENTER);
    d.shot("13-maze-dialog");
    d.press(CENTER);
    d.press(RIGHT);
    d.shot("14-games-snake");
    d.press(CENTER);
    d.ctx.painted = false;
    d.wait(25);
    d.shot("15-snake");
    let mut paints = 0;
    for _ in 0..40 {
        d.ctx.painted = false;
        d.wait(25);
        paints += d.ctx.painted as u32;
    }
    assert!((5..=14).contains(&paints), "snake repaints a second: {paints}");
    d.press(CENTER);
    d.shot("16-snake-paused");
    d.press(LEFT);
    d.press(RIGHT);
    d.shot("17-games-back");
    d.press(CENTER);
    d.press(UP);
    d.press(RIGHT);
    assert!(d.shot("18-home-again") == bt, "back on the same home screen");
    // every tile answers a tap at its corners, and nothing between them does
    for (x, y) in [(162, 30), (233, 109)] {
        assert!(d.tap(x, y).is_none());
        d.press(CENTER);
    }
    assert!(d.tap(81, 60).is_none() && d.tap(120, 113).is_none());
    // locked
    let mut l = Device::new(&dir, None, true, true);
    l.shot("19-locked");
    assert!(matches!(l.press(CENTER), Some(HomeAction::Unlock)));
    l.press(LEFT);
    l.press(DOWN);
    l.shot("20-locked-games");
    assert!(l.press(CENTER).is_none(), "games play without the PIN");
    // no PIN, notifications
    let mut n = Device::new(&dir, Some(Notification { text: TString("PIN NOT SET"), level: NotificationLevel::Warning }), false, false);
    n.shot("21-notification");
    n.tap(120, 160);
    n.press(CENTER);
    n.shot("22-no-pin");
    let a = Device::new(&dir, Some(Notification { text: TString("A very long notification that cannot fit the bar"), level: NotificationLevel::Alert }), false, true);
    a.shot("23-long-notification");
    // text that must fit its box
    use ambire_night::{text_width, Face};
    for s in ["Slide the switch off AIR", "Open Ambire, USB or BT", "Setting unchanged"] {
        assert!(text_width(Face::Text, s) <= 146, "{s}: {}", text_width(Face::Text, s));
    }
    for s in ["Wallet", "Bluetooth", "Air-gap", "Games", "Settings", "Switch", "Maze", "Snake", "Back", "Lock", "Scramble"] {
        for c in s.chars() {
            assert!(text_width(Face::Name, &c.to_string()) > 0, "bake.py leaves {c:?} out of the big font");
        }
    }
    // the widest letters keep their whole width
    assert!(text_width(Face::Name, "W") > 16 && text_width(Face::Name, "WWWW") > 4 * text_width(Face::Name, "l"));
    println!("ok");
}
