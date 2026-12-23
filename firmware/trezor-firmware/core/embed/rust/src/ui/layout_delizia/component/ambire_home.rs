//! Ambire boards, [ambire_joystick]: the home screen, a 2000s phone's grid
//! (design "Seven Night"; its glass, light and artwork are in ambire_night.rs).
//!
//! A 3x2 grid of glass tiles (Wallet, Bluetooth, Air-gap, Games, Settings and
//! the side switch) on Ambire Black, with a status bar, the selected tile's
//! name and a soft key. The airgap switch decides which links are live: off
//! AIR the wallet (USB) and Bluetooth, on AIR the QR codes.
//!
//! The joystick moves the cursor and its centre press selects (a long press
//! still switches the device off); a tap selects too, on a tile or on the
//! selected one's name and soft key below. Games (the 3D maze, snake
//! and the RC car) and Settings run inside this component: only Bluetooth pairing, the
//! airgap menu and locking go back to the firmware.

use sys::time::{Duration, Instant};
use without_alloc::alloc::LocalAllocLeakExt;

#[cfg(feature = "ambire_game")]
use super::ambire_game::Game;
use super::ambire_car::Car;
use super::ambire_skin;
use super::ambire_night::{self as night, Face, Icon, AMBER, HEAT, INK, SKY};
use crate::storage;
use crate::strutil::TString;
use crate::trezorhal::{car, joystick};
use crate::ui::component::{Event, EventCtx, Timer};
use crate::ui::display::accent::{self, Rgb, ACCENTS};
use crate::ui::event::TouchEvent;
use crate::ui::geometry::{Offset, Point, Rect};
use crate::ui::notification::{Notification, NotificationLevel};
use crate::ui::shape::{Canvas, DrawingCache, Rgb565Canvas, Renderer, Shape, ShapeClone};

/// What the home screen hands back to the firmware
pub enum HomeAction {
    Bluetooth,
    Airgap,
    Lock,
    /// On the lock screen: a tile that needs the PIN was selected
    Unlock,
}

// ---------------------------------------------------------------- joystick

/// Which way each of the netlist's contacts points on the device (the ALPS
/// drawing's A/B/C/D, docs/design.md bring-up item 18), read on a v4 board
/// (2026-11-25): left A, down C, right D, so up B.
const UP: u32 = joystick::B;
const RIGHT: u32 = joystick::D;
const DOWN: u32 = joystick::C;
const LEFT: u32 = joystick::A;
const DIRS: u32 = UP | RIGHT | DOWN | LEFT;

const POLL_MS: u32 = 25;
/// A held direction repeats in lists after this long, then this often
const REPEAT_DELAY_MS: u32 = 380;
const REPEAT_MS: u32 = 140;
/// A centre press longer than this selects nothing: it is on its way to the
/// 3 s power-off
const SELECT_MAX_MS: u32 = 900;

#[derive(Clone, Copy, PartialEq)]
enum Key {
    Up,
    Down,
    Left,
    Right,
    Select,
}

/// Up to 5 digits, without core::fmt
pub fn number(n: u32, buf: &mut [u8; 5]) -> &str {
    let mut n = n.min(99999);
    let mut i = buf.len();
    loop {
        i -= 1;
        buf[i] = b'0' + (n % 10) as u8;
        n /= 10;
        if n == 0 || i == 0 {
            break;
        }
    }
    // SAFETY: only ASCII digits were written
    unsafe { core::str::from_utf8_unchecked(&buf[i..]) }
}

// ---------------------------------------------------------------- model

#[derive(Clone, Copy, PartialEq)]
enum Tile {
    Wallet,
    Bluetooth,
    Air,
    Games,
    Settings,
    Switch,
}

const TILES: [Tile; 6] = [
    Tile::Wallet,
    Tile::Bluetooth,
    Tile::Air,
    Tile::Games,
    Tile::Settings,
    Tile::Switch,
];

impl Tile {
    fn name(self) -> &'static str {
        match self {
            Tile::Wallet => "Wallet",
            Tile::Bluetooth => "Bluetooth",
            Tile::Air => "Air-gap",
            Tile::Games => "Games",
            Tile::Settings => "Settings",
            Tile::Switch => "Switch",
        }
    }

    fn icon(self) -> Option<Icon> {
        match self {
            Tile::Wallet => Some(Icon::Wallet),
            Tile::Bluetooth => Some(Icon::Bluetooth),
            Tile::Air => Some(Icon::Air),
            Tile::Games => Some(Icon::Games),
            Tile::Settings => Some(Icon::Settings),
            Tile::Switch => None,
        }
    }

    /// Needs the device unlocked: the links and the settings (the games and
    /// the switch hold nothing)
    fn needs_pin(self) -> bool {
        matches!(self, Tile::Wallet | Tile::Bluetooth | Tile::Air | Tile::Settings)
    }

    /// A link the airgap switch turns on or off: Some(live)
    fn link(self, airgapped: bool) -> Option<bool> {
        match self {
            Tile::Wallet | Tile::Bluetooth => Some(!airgapped),
            Tile::Air => Some(airgapped),
            _ => None,
        }
    }
}

#[derive(Clone, Copy, PartialEq)]
enum Screen {
    Grid,
    Games,
    Settings,
    /// The choice of accent, shown on the whole screen as the cursor moves
    Accent,
    Snake,
    #[cfg(feature = "ambire_game")]
    Maze,
    Car,
}

/// A page that explains something; any key or a tap goes back
#[derive(Clone, Copy, PartialEq)]
enum Page {
    /// How to connect the wallet
    Connect,
    /// This link is off: slide the switch. Leaves by itself when that is done
    LinkOff(Tile),
    /// What the switch does, and where it is
    Switch,
    NoPin,
    NotSaved,
    /// On AIR there is no radio to drive a car with
    CarOff,
    /// The car game until its car obeys
    Car(car::State),
    #[cfg(not(feature = "ambire_game"))]
    NoMaze,
}

impl Page {
    fn title(self) -> &'static str {
        match self {
            Page::Connect => "Connect",
            Page::LinkOff(tile) => tile.name(),
            Page::Switch => "Air-gap switch",
            Page::NoPin => "Lock",
            Page::NotSaved => "Not saved",
            Page::CarOff | Page::Car(_) => "RC car",
            #[cfg(not(feature = "ambire_game"))]
            Page::NoMaze => "Maze",
        }
    }

    fn lines(self, airgapped: bool) -> [&'static str; 3] {
        match self {
            Page::Connect => ["Open the Ambire app", "and connect by USB", "or Bluetooth."],
            Page::LinkOff(Tile::Air) => ["Slide the switch", "down to sign with", "QR codes."],
            Page::LinkOff(_) => ["Slide the switch", "up to use USB", "and Bluetooth."],
            Page::Switch if airgapped => ["Only QR codes go in", "and out. Slide it up", "for USB and Bluetooth."],
            Page::Switch => ["USB and Bluetooth", "are on. Slide it down", "to cut them off."],
            Page::NoPin => ["Set a PIN first.", "Without one, the", "device cannot lock."],
            Page::NotSaved => ["The setting could", "not be saved.", "Please try again."],
            Page::CarOff => ["Slide the switch up:", "the car needs", "Bluetooth."],
            Page::Car(state) => match state {
                car::State::Connecting => ["Car found.", "Connecting...", ""],
                car::State::Unsupported => ["This car does not", "understand this", "remote."],
                car::State::NoRadio => ["Waiting for", "Bluetooth to start.", ""],
                car::State::OldRadio => ["The Bluetooth radio", "needs an update", "to drive cars."],
                car::State::BluetoothOff => ["Bluetooth is off.", "Turn it on from the", "Bluetooth tile."],
                _ => ["Switch your Shell", "car on and close", "its phone app."],
            },
            #[cfg(not(feature = "ambire_game"))]
            Page::NoMaze => ["The maze is not in", "this version.", ""],
        }
    }
}

struct ListItem {
    name: &'static str,
    sub: &'static str,
}

/// The games grid: two rows of two tiles
const GAMES_LIST: [ListItem; 4] = [
    ListItem { name: "Maze", sub: "3D, find the exit" },
    ListItem { name: "Snake", sub: "Eat and grow" },
    ListItem { name: "RC car", sub: "Drive a Shell car" },
    ListItem { name: "Back", sub: "To the home screen" },
];
const SETTINGS_LIST: [ListItem; 4] = [
    ListItem { name: "Lock", sub: "Lock the device" },
    // its second line is the setting's state: `Home::item_sub`
    ListItem { name: "Scramble", sub: "" },
    ListItem { name: "Accent colour", sub: "" },
    ListItem { name: "Back", sub: "To the home screen" },
];

// ---------------------------------------------------------------- snake

const SNAKE_COLS: i16 = 28;
const SNAKE_ROWS: i16 = 32;
/// A cell is 8 px
const SNAKE_X: i16 = 8;
const SNAKE_Y: i16 = 29;
const SNAKE_MAX: usize = 256;

struct Snake {
    /// A ring of cells, `head` the newest
    body: [(i8, i8); SNAKE_MAX],
    head: usize,
    len: usize,
    dir: (i8, i8),
    next_dir: (i8, i8),
    food: (i8, i8),
    score: u32,
    last_step: Instant,
    started: Instant,
    over: bool,
    paused: bool,
    seed: u32,
}

impl Snake {
    fn new() -> Self {
        Self {
            body: [(0, 0); SNAKE_MAX],
            head: 0,
            len: 0,
            dir: (1, 0),
            next_dir: (1, 0),
            food: (0, 0),
            score: 0,
            last_step: Instant::now(),
            started: Instant::now(),
            over: false,
            paused: false,
            seed: 1,
        }
    }

    fn random(&mut self) -> u32 {
        // xorshift32
        let mut x = self.seed;
        x ^= x << 13;
        x ^= x >> 17;
        x ^= x << 5;
        self.seed = x;
        x
    }

    fn start(&mut self) {
        let now = Instant::now();
        // the time of the press is the only entropy a game needs
        self.seed = (sys::time::ticks_us() as u32) | 1;
        self.len = 4;
        self.head = 3;
        for i in 0..4 {
            self.body[i] = (4 + i as i8, (SNAKE_ROWS / 2) as i8);
        }
        self.dir = (1, 0);
        self.next_dir = (1, 0);
        self.score = 0;
        self.over = false;
        self.paused = false;
        self.last_step = now;
        self.started = now;
        self.place_food();
    }

    fn cell(&self, i: usize) -> (i8, i8) {
        self.body[(self.head + SNAKE_MAX - i) % SNAKE_MAX]
    }

    fn occupied(&self, c: (i8, i8)) -> bool {
        (0..self.len).any(|i| self.cell(i) == c)
    }

    fn place_food(&mut self) {
        for _ in 0..64 {
            let x = (self.random() % SNAKE_COLS as u32) as i8;
            let y = (self.random() % SNAKE_ROWS as u32) as i8;
            if !self.occupied((x, y)) {
                self.food = (x, y);
                return;
            }
        }
    }

    fn steer(&mut self, d: (i8, i8)) {
        // never straight back into the neck
        if (d.0 + self.dir.0, d.1 + self.dir.1) != (0, 0) {
            self.next_dir = d;
        }
    }

    /// The food blinks while the game runs
    fn food_shown(&self, now: Instant) -> bool {
        self.over
            || self.paused
            || now.saturating_duration_since(self.started).to_millis() / 250 % 2 == 0
    }

    fn step_ms(&self) -> u32 {
        160u32.saturating_sub(self.score * 4).max(70)
    }

    /// Moves when it is time; true when something changed
    fn tick(&mut self, now: Instant) -> bool {
        if self.over || self.paused {
            return false;
        }
        if now.saturating_duration_since(self.last_step).to_millis() < self.step_ms() {
            return false;
        }
        self.last_step = now;
        self.dir = self.next_dir;
        let (hx, hy) = self.cell(0);
        // the field wraps round, like the phones' later snakes
        let next = (
            (hx as i16 + self.dir.0 as i16).rem_euclid(SNAKE_COLS) as i8,
            (hy as i16 + self.dir.1 as i16).rem_euclid(SNAKE_ROWS) as i8,
        );
        let eats = next == self.food;
        // the tail moves away this step, unless it grows
        let body_len = if eats { self.len } else { self.len - 1 };
        if (0..body_len).any(|i| self.cell(i) == next) {
            self.over = true;
            return true;
        }
        self.head = (self.head + 1) % SNAKE_MAX;
        self.body[self.head] = next;
        if eats {
            self.len = (self.len + 1).min(SNAKE_MAX);
            self.score += 1;
            self.place_food();
        }
        true
    }

    fn paint(&self, cv: &mut dyn Canvas) {
        night::field(cv, SNAKE_X, SNAKE_Y, SNAKE_COLS * 8, SNAKE_ROWS * 8);
        let at = |(x, y): (i8, i8)| (SNAKE_X + x as i16 * 8, SNAKE_Y + y as i16 * 8);
        if self.food_shown(Instant::now()) {
            let (x, y) = at(self.food);
            night::orb(cv, x + 4, y + 4, 3.8, (0xff, 0xb0, 0xa0), HEAT);
        }
        for i in (0..self.len).rev() {
            let (x, y) = at(self.cell(i));
            night::bead(cv, x, y, i == 0);
        }
    }
}

// ---------------------------------------------------------------- screen parts

const TILE_W: i16 = 72;
const TILE_H: i16 = 80;

/// The title bar of a page ends here, as on Trezor's
const PAGE_TITLE: i16 = 44;
/// From here down (the selected item's name and the soft key) a tap does what
/// the soft key says
const ACTION_TOP: i16 = 216;
/// Where the airgap switch is on v4, beside the screen on its left: the lever
/// is 51 mm down the board (SW_AIR), the 320 rows run from 7.5 to 56.5 mm.
/// That is row 284; the arrow points at the part of it above the bottom bar.
const SWITCH_Y: i16 = 272;

fn tile_pos(i: usize) -> Point {
    Point::new(6 + (i % 3) as i16 * 78, 30 + (i / 3) as i16 * 88)
}

fn games_pos(i: usize) -> Point {
    Point::new(45 + (i % 2) as i16 * 78, 30 + (i / 2) as i16 * 88)
}

fn tile_rect(at: Point) -> Rect {
    Rect::from_top_left_and_size(at, Offset::new(TILE_W, TILE_H))
}

/// The settings' rows
fn row_rect(i: usize) -> Rect {
    Rect::from_top_left_and_size(Point::new(12, 30 + i as i16 * 46), Offset::new(216, 42))
}

/// The accents' keys, Ambire's own colours first
fn accent_rect(i: usize) -> Rect {
    let at = Point::new(7 + (i % 4) as i16 * 58, 30 + (i / 4) as i16 * 92);
    Rect::from_top_left_and_size(at, Offset::new(52, 84))
}

/// Paints the wallpaper in the saved accent, for a new home screen
pub fn paint_wallpaper(canvas: &mut Rgb565Canvas) {
    accent::set(storage::get_accent());
    night::paint_wallpaper(canvas);
}

fn paint_soft_key(cv: &mut dyn Canvas, s: &str) {
    night::text_lit(cv, Face::Text, s, 120, 312, INK);
}

/// The label band: the selected item's name, a coloured line under it
fn paint_name(cv: &mut dyn Canvas, name: &str, sub: &str, sub_c: Rgb) {
    night::text_lit(cv, Face::Name, name, 120, 238, INK);
    night::text_lit(cv, Face::Text, sub, 120, 262, sub_c);
}

// ---------------------------------------------------------------- home

pub struct Home {
    /// The lock screen: the tiles that need the PIN ask for it
    locked: bool,
    /// A PIN is set, so Lock can lock
    lockable: bool,
    /// The setting: the PIN pad's digits are shuffled
    pin_scramble: bool,
    /// The wallpaper still has the accent before
    recoloured: bool,
    screen: Screen,
    sel: usize,
    list_sel: usize,
    page: Option<Page>,
    airgapped: bool,
    label: TString<'static>,
    notification: Option<Notification>,
    poll: Timer,
    held: u32,
    /// A held direction repeats: since when, and after how long
    repeat: Option<(Instant, u32)>,
    center_down: Option<Instant>,
    /// The centre press counts only once it was seen released here (not the
    /// press that woke the device, nor one that began on another screen)
    center_armed: bool,
    touch_start: Option<Point>,
    snake: Snake,
    food_drawn: bool,
    #[cfg(feature = "ambire_game")]
    maze: Game,
    car: Car,
}

impl Home {
    pub fn new(
        label: TString<'static>,
        notification: Option<Notification>,
        locked: bool,
        lockable: bool,
    ) -> Self {
        Self {
            locked,
            lockable,
            pin_scramble: storage::get_pin_scramble(),
            recoloured: false,
            screen: Screen::Grid,
            sel: 1,
            list_sel: 0,
            page: None,
            airgapped: Self::read_airgap(),
            label,
            notification,
            poll: Timer::new(),
            held: 0,
            repeat: None,
            center_down: None,
            center_armed: false,
            touch_start: None,
            snake: Snake::new(),
            food_drawn: true,
            #[cfg(feature = "ambire_game")]
            maze: Game::new(),
            car: Car::new(),
        }
    }

    fn read_airgap() -> bool {
        #[cfg(feature = "ambire_airgap")]
        return crate::trezorhal::airgap::engaged();
        #[cfg(not(feature = "ambire_airgap"))]
        return false;
    }

    /// True while the 3D maze has the whole screen
    pub fn draws_own_background(&self) -> bool {
        #[cfg(feature = "ambire_game")]
        return self.screen == Screen::Maze;
        #[cfg(not(feature = "ambire_game"))]
        return false;
    }

    /// Repaints the wallpaper if the accent changed since
    pub fn refresh_wallpaper(&mut self, canvas: &mut Rgb565Canvas) {
        if core::mem::take(&mut self.recoloured) {
            night::paint_wallpaper(canvas);
        }
    }

    fn use_accent(&mut self, ctx: &mut EventCtx, i: usize) {
        self.recoloured |= i != accent::index();
        accent::set(i);
        ctx.request_paint();
    }

    fn show(&mut self, ctx: &mut EventCtx, page: Page) {
        self.page = Some(page);
        ctx.request_paint();
    }

    fn go(&mut self, ctx: &mut EventCtx, screen: Screen) {
        self.screen = screen;
        self.list_sel = 0;
        self.page = None;
        ctx.request_paint();
    }

    pub fn event(&mut self, ctx: &mut EventCtx, event: Event) -> Option<HomeAction> {
        #[cfg(feature = "ambire_game")]
        if self.screen == Screen::Maze {
            // the maze takes its touches and animation frames; it ends itself
            // on its exit corner
            self.maze.event(ctx, event);
            if !self.maze.is_active() {
                self.go(ctx, Screen::Games);
            }
        }

        match event {
            Event::Attach(_) => {
                self.poll.start(ctx, Duration::from_millis(POLL_MS));
                ctx.request_paint();
                None
            }
            Event::Timer(_) if self.poll.expire(event) => {
                self.poll.start(ctx, Duration::from_millis(POLL_MS));
                self.tick(ctx)
            }
            Event::Touch(TouchEvent::TouchStart(p)) => {
                self.touch_start = Some(p);
                None
            }
            Event::Touch(TouchEvent::TouchEnd(_)) => match self.touch_start.take() {
                Some(p) => self.tap(ctx, p),
                None => None,
            },
            _ => None,
        }
    }

    /// Polls the joystick and the airgap switch; runs the snake
    fn tick(&mut self, ctx: &mut EventCtx) -> Option<HomeAction> {
        let now = Instant::now();

        let airgapped = Self::read_airgap();
        if airgapped != self.airgapped {
            self.airgapped = airgapped;
            if let Some(Page::LinkOff(_)) = self.page {
                // done as the page asked: the link is on
                self.page = None;
            }
            ctx.request_paint();
        }

        let contacts = joystick::read() & joystick::CONTACTS;
        let mut action = None;

        // the centre press selects on its release, if it was short
        if contacts & joystick::CENTER != 0 {
            if self.center_down.is_none() && self.center_armed {
                self.center_down = Some(now);
            }
        } else {
            if let Some(t) = self.center_down.take() {
                if now.saturating_duration_since(t).to_millis() <= SELECT_MAX_MS {
                    action = self.key(ctx, Key::Select);
                }
            }
            self.center_armed = true;
        }

        let dirs = contacts & DIRS;
        let pressed = dirs & !self.held;
        let repeats = dirs != 0
            && pressed == 0
            && self
                .repeat
                .is_some_and(|(since, wait)| now.saturating_duration_since(since).to_millis() >= wait);
        #[cfg(feature = "ambire_game")]
        if self.screen == Screen::Maze && dirs != self.held {
            self.maze
                .steer(dirs & UP != 0, dirs & DOWN != 0, dirs & LEFT != 0, dirs & RIGHT != 0);
        }
        self.held = dirs;
        if dirs == 0 {
            self.repeat = None;
        } else if pressed != 0 || repeats {
            let wait = if pressed != 0 { REPEAT_DELAY_MS } else { REPEAT_MS };
            self.repeat = Some((now, wait));
            let bits = if pressed != 0 { pressed } else { dirs };
            for (bit, key) in [(UP, Key::Up), (DOWN, Key::Down), (LEFT, Key::Left), (RIGHT, Key::Right)] {
                if bits & bit != 0 {
                    action = action.or(self.key(ctx, key));
                    break;
                }
            }
        }

        if self.screen == Screen::Snake {
            let food = self.snake.food_shown(now);
            // a step, or the food's blink
            if self.snake.tick(now) || food != self.food_drawn {
                self.food_drawn = food;
                ctx.request_paint();
            }
        }
        if self.screen == Screen::Car {
            let mut held = 0;
            for (bit, control) in
                [(UP, car::FORWARD), (DOWN, car::BACK), (LEFT, car::LEFT), (RIGHT, car::RIGHT)]
            {
                held |= if dirs & bit != 0 { control } else { 0 };
            }
            if self.car.tick(held) {
                ctx.request_paint();
            }
        }
        action
    }

    fn key(&mut self, ctx: &mut EventCtx, key: Key) -> Option<HomeAction> {
        if self.page.take().is_some() {
            ctx.request_paint();
            return None;
        }
        match self.screen {
            Screen::Grid => {
                let (mut c, mut r) = (self.sel % 3, self.sel / 3);
                match key {
                    Key::Left => c = (c + 2) % 3,
                    Key::Right => c = (c + 1) % 3,
                    Key::Up | Key::Down => r = 1 - r,
                    Key::Select => return self.select_tile(ctx),
                }
                self.sel = r * 3 + c;
                ctx.request_paint();
                None
            }
            Screen::Games => {
                match key {
                    Key::Left | Key::Right => self.list_sel ^= 1,
                    Key::Up | Key::Down => self.list_sel ^= 2,
                    Key::Select => return self.select_item(ctx),
                }
                ctx.request_paint();
                None
            }
            Screen::Settings => {
                let n = SETTINGS_LIST.len();
                match key {
                    Key::Up => self.list_sel = (self.list_sel + n - 1) % n,
                    Key::Down => self.list_sel = (self.list_sel + 1) % n,
                    Key::Left => self.go(ctx, Screen::Grid),
                    Key::Right => {}
                    Key::Select => return self.select_item(ctx),
                }
                ctx.request_paint();
                None
            }
            Screen::Accent => {
                let i = self.list_sel;
                self.list_sel = match key {
                    Key::Left => i / 4 * 4 + (i + 3) % 4,
                    Key::Right => i / 4 * 4 + (i + 1) % 4,
                    Key::Up | Key::Down => (i + 4) % ACCENTS.len(),
                    Key::Select => return self.select_item(ctx),
                };
                self.use_accent(ctx, self.list_sel);
                None
            }
            Screen::Snake => {
                let stopped = self.snake.paused || self.snake.over;
                let s = &mut self.snake;
                match key {
                    Key::Up => s.steer((0, -1)),
                    Key::Down => s.steer((0, 1)),
                    Key::Left if stopped => {
                        self.go(ctx, Screen::Games);
                        self.list_sel = 1;
                        return None;
                    }
                    Key::Left => s.steer((-1, 0)),
                    Key::Right => s.steer((1, 0)),
                    Key::Select if s.over => s.start(),
                    Key::Select => {
                        s.paused = !s.paused;
                        // a resumed game takes its next step a full step later
                        s.last_step = Instant::now();
                    }
                }
                ctx.request_paint();
                None
            }
            #[cfg(feature = "ambire_game")]
            Screen::Maze => {
                if key == Key::Select {
                    self.maze.stop(ctx);
                    self.go(ctx, Screen::Games);
                }
                None
            }
            Screen::Car => {
                match key {
                    // the page until there is a car: back
                    Key::Select if !self.car.ready() => self.leave_car(ctx),
                    Key::Select => self.car.toggle_pause(),
                    // the joystick drives, but for the choices of a stopped car
                    _ if !self.car.paused() => return None,
                    Key::Up => self.car.toggle_lights(),
                    Key::Right => self.car.toggle_turbo(),
                    Key::Left => self.leave_car(ctx),
                    Key::Down => {}
                }
                ctx.request_paint();
                None
            }
        }
    }

    /// Stops the car, lets it go and returns to the games
    fn leave_car(&mut self, ctx: &mut EventCtx) {
        car::stop();
        self.go(ctx, Screen::Games);
        self.list_sel = 2;
    }

    fn select_tile(&mut self, ctx: &mut EventCtx) -> Option<HomeAction> {
        let tile = TILES[self.sel];
        if self.locked && tile.needs_pin() {
            return Some(HomeAction::Unlock);
        }
        match (tile, tile.link(self.airgapped)) {
            (_, Some(false)) => self.show(ctx, Page::LinkOff(tile)),
            (Tile::Wallet, _) => self.show(ctx, Page::Connect),
            (Tile::Bluetooth, _) => return Some(HomeAction::Bluetooth),
            (Tile::Air, _) => return Some(HomeAction::Airgap),
            (Tile::Games, _) => self.go(ctx, Screen::Games),
            (Tile::Settings, _) => self.go(ctx, Screen::Settings),
            (Tile::Switch, _) => self.show(ctx, Page::Switch),
        }
        None
    }

    fn select_item(&mut self, ctx: &mut EventCtx) -> Option<HomeAction> {
        match (self.screen, self.list_sel) {
            #[cfg(feature = "ambire_game")]
            (Screen::Games, 0) => {
                self.go(ctx, Screen::Maze);
                self.maze.start(ctx);
            }
            #[cfg(not(feature = "ambire_game"))]
            (Screen::Games, 0) => self.show(ctx, Page::NoMaze),
            (Screen::Games, 1) => {
                self.go(ctx, Screen::Snake);
                self.snake.start();
            }
            (Screen::Games, 2) => {
                self.go(ctx, Screen::Car);
                self.car.start();
            }
            // without a PIN the firmware cannot lock, and would just come back
            (Screen::Settings, 0) if !self.lockable => self.show(ctx, Page::NoPin),
            (Screen::Settings, 0) => return Some(HomeAction::Lock),
            (Screen::Settings, 1) => match storage::set_pin_scramble(!self.pin_scramble) {
                Ok(()) => {
                    self.pin_scramble = !self.pin_scramble;
                    ctx.request_paint();
                }
                Err(_) => self.show(ctx, Page::NotSaved),
            },
            (Screen::Settings, 2) => {
                self.go(ctx, Screen::Accent);
                self.list_sel = accent::index();
            }
            (Screen::Accent, i) => {
                self.go(ctx, Screen::Settings);
                self.list_sel = 2;
                if storage::set_accent(i).is_err() {
                    self.use_accent(ctx, storage::get_accent());
                    self.show(ctx, Page::NotSaved);
                }
            }
            (Screen::Games, _) => {
                self.go(ctx, Screen::Grid);
                self.sel = 3;
            }
            _ => {
                self.go(ctx, Screen::Grid);
                self.sel = 4;
            }
        }
        None
    }

    fn tap(&mut self, ctx: &mut EventCtx, p: Point) -> Option<HomeAction> {
        if self.page.is_some() {
            return self.key(ctx, Key::Select);
        }
        match self.screen {
            Screen::Grid | Screen::Games | Screen::Settings | Screen::Accent
                if p.y >= ACTION_TOP =>
            {
                self.key(ctx, Key::Select)
            }
            Screen::Grid => {
                for i in 0..6 {
                    if tile_rect(tile_pos(i)).contains(p) {
                        self.sel = i;
                        ctx.request_paint();
                        return self.select_tile(ctx);
                    }
                }
                None
            }
            Screen::Games => {
                for i in 0..GAMES_LIST.len() {
                    if tile_rect(games_pos(i)).contains(p) {
                        self.list_sel = i;
                        ctx.request_paint();
                        return self.select_item(ctx);
                    }
                }
                None
            }
            Screen::Settings => {
                for i in 0..SETTINGS_LIST.len() {
                    if row_rect(i).contains(p) {
                        self.list_sel = i;
                        return self.select_item(ctx);
                    }
                }
                None
            }
            Screen::Accent => {
                // a first tap shows it, a second one (or the soft key) takes it
                let i = (0..ACCENTS.len()).find(|&i| accent_rect(i).contains(p))?;
                if i == self.list_sel {
                    return self.select_item(ctx);
                }
                self.list_sel = i;
                self.use_accent(ctx, i);
                None
            }
            Screen::Snake => {
                // the top-left corner leaves, and so does "Left: quit" on the
                // soft key's right half; anything else pauses
                let stopped = self.snake.paused || self.snake.over;
                if (p.x < 80 && p.y < night::BAR_TOP)
                    || (stopped && p.x >= 120 && p.y >= night::BAR_BOTTOM - 12)
                {
                    self.go(ctx, Screen::Games);
                    self.list_sel = 1;
                    None
                } else {
                    self.key(ctx, Key::Select)
                }
            }
            #[cfg(feature = "ambire_game")]
            Screen::Maze => None,
            Screen::Car => {
                // as in snake: the top-left corner leaves, and so does
                // "Left: quit"; the soft key is a press
                let bottom = p.y >= night::BAR_BOTTOM - 12;
                if (p.x < 80 && p.y < night::BAR_TOP) || (self.car.paused() && p.x >= 120 && bottom) {
                    self.leave_car(ctx);
                } else if !self.car.ready() || bottom {
                    return self.key(ctx, Key::Select);
                } else {
                    match Car::key_at(p) {
                        Some(0) => self.car.toggle_lights(),
                        Some(_) => self.car.toggle_turbo(),
                        None => return None,
                    }
                    ctx.request_paint();
                }
                None
            }
        }
    }

    // ------------------------------------------------------------ render

    /// Draws everything over the wallpaper (the caller blits it first, unless
    /// `draws_own_background`)
    pub fn render<'s>(&'s self, t: &mut impl Renderer<'s>) {
        #[cfg(feature = "ambire_game")]
        if self.screen == Screen::Maze {
            self.maze.render(t);
            return;
        }
        t.render_shape(Frame { home: self });
    }

    fn paint(&self, cv: &mut dyn Canvas) {
        if let Some(page) = self.page {
            self.paint_page(cv, page);
            return;
        }
        match self.screen {
            #[cfg(feature = "ambire_game")]
            Screen::Maze => return,
            Screen::Grid => self.paint_grid(cv),
            Screen::Games => self.paint_games(cv),
            Screen::Settings => self.paint_settings(cv),
            Screen::Accent => self.paint_accents(cv),
            Screen::Snake => self.paint_snake(cv),
            Screen::Car if self.car.ready() => {
                self.car.paint(cv);
                paint_soft_key(cv, self.car.soft_key());
            }
            Screen::Car if self.airgapped => self.paint_page(cv, Page::CarOff),
            Screen::Car => self.paint_page(cv, Page::Car(self.car.state())),
        }
    }

    /// Laid out like Trezor's pages: title, content, what a press does
    fn paint_page(&self, cv: &mut dyn Canvas, page: Page) {
        ambire_skin::paint_bars(cv, PAGE_TITLE, night::BAR_BOTTOM);
        night::text(cv, Face::Name, page.title(), 7, 27, INK);
        let icon = match page {
            Page::LinkOff(Tile::Air) => Icon::Air,
            Page::Switch if self.airgapped => Icon::Air,
            Page::LinkOff(_) | Page::Switch => Icon::Bluetooth,
            Page::Connect => Icon::Wallet,
            Page::NoPin | Page::NotSaved => Icon::Settings,
            Page::CarOff | Page::Car(_) => Icon::Car,
            #[cfg(not(feature = "ambire_game"))]
            Page::NoMaze => Icon::Maze,
        };
        night::draw_icon(cv, icon, 120, 108, 1, 255);
        if page == Page::NoPin {
            night::draw_icon(cv, Icon::Lock, 142, 128, 1, 255);
        }
        if matches!(page, Page::LinkOff(_) | Page::Switch | Page::CarOff) {
            night::point_left(cv, SWITCH_Y);
            night::text(cv, Face::Text, "The switch is here", 72, SWITCH_Y + 6, accent::now().text);
        }
        for (i, line) in page.lines(self.airgapped).into_iter().enumerate() {
            night::text_lit(cv, Face::Name, line, 120, 180 + 26 * i as i16, INK);
        }
        paint_soft_key(cv, "Back");
    }

    /// The live link's icon; the screen's title, or on the home screen the
    /// notification when there is one and the device's name when not
    fn paint_status(&self, cv: &mut dyn Canvas, title: Option<&str>) {
        let link = if self.airgapped { Icon::Air } else { Icon::Bluetooth };
        night::draw_icon(cv, link, 14, 11, 4, 255);
        let mut put = |s: &str, c: Rgb| {
            night::text_lit(cv, Face::Text, night::fit(Face::Text, s, 188), 120, 17, c);
        };
        match (title, &self.notification) {
            (Some(s), _) => put(s, INK),
            (None, Some(n)) => {
                let c = match n.level {
                    NotificationLevel::Alert => HEAT,
                    NotificationLevel::Warning => AMBER,
                    _ => accent::now().text,
                };
                n.text.map(|s| put(s, c));
            }
            (None, None) => self.label.map(|s| put(s, INK)),
        }
    }

    fn paint_grid(&self, cv: &mut dyn Canvas) {
        self.paint_status(cv, None);
        for (i, &tile) in TILES.iter().enumerate() {
            let at = tile_pos(i);
            night::tile(cv, at.x, at.y, TILE_W, TILE_H, i == self.sel);
            let link = tile.link(self.airgapped);
            let off = (self.locked && tile.needs_pin()) || link == Some(false);
            if let Some(icon) = tile.icon() {
                night::draw_icon(cv, icon, at.x + 36, at.y + 36, 1, if off { 115 } else { 255 });
            } else {
                // off AIR on the left, AIR on the right
                night::switch(cv, at.x + 10, at.y + 18, 52, 20, self.airgapped);
                for (icon, x, live) in
                    [(Icon::Bluetooth, 20, !self.airgapped), (Icon::Air, 52, self.airgapped)]
                {
                    night::draw_icon(cv, icon, at.x + x, at.y + 54, 4, if live { 255 } else { 102 });
                }
            }
            if off {
                night::draw_icon(cv, Icon::Lock, at.x + 59, at.y + 64, 1, 255);
            }
            if link == Some(true) && !self.locked {
                night::live_mark(cv, at.x + 36, at.y + 68);
            }
        }

        let tile = TILES[self.sel];
        let link = tile.link(self.airgapped);
        if self.locked && tile.needs_pin() {
            paint_name(cv, tile.name(), "Locked: PIN needed", HEAT);
            paint_soft_key(cv, "Unlock");
            return;
        }
        let (sub, sub_c) = match (tile, link) {
            (_, Some(false)) if self.airgapped => ("Off: air-gapped", HEAT),
            (_, Some(false)) => ("Off: connected", HEAT),
            (Tile::Wallet, _) => ("Live: USB", accent::now().text),
            (_, Some(true)) => ("Live", accent::now().text),
            (Tile::Switch, _) if self.airgapped => ("Air-gapped", accent::now().text),
            (Tile::Switch, _) => ("Connected", accent::now().text),
            (Tile::Games, _) => ("Maze, Snake, RC car", SKY),
            _ => ("Device", SKY),
        };
        paint_name(cv, tile.name(), sub, sub_c);
        let slide = tile == Tile::Switch || link == Some(false);
        paint_soft_key(cv, if slide { "Show how" } else { "Select" });
    }

    fn paint_settings(&self, cv: &mut dyn Canvas) {
        self.paint_status(cv, Some("Settings"));
        for (i, item) in SETTINGS_LIST.iter().enumerate() {
            let r = row_rect(i);
            night::tile(cv, r.x0, r.y0, r.width(), r.height(), i == self.list_sel);
            night::text(cv, Face::Name, item.name, r.x0 + 18, r.y0 + 28, INK);
        }
        let item = &SETTINGS_LIST[self.list_sel];
        let (sub, soft) = match (self.list_sel, self.pin_scramble) {
            (1, true) => ("PIN pad shuffled: on", "Turn off"),
            (1, false) => ("PIN pad shuffled: off", "Turn on"),
            (2, _) => (accent::now().name, "Change"),
            _ => (item.sub, "Select"),
        };
        paint_name(cv, item.name, sub, SKY);
        paint_soft_key(cv, soft);
    }

    fn paint_accents(&self, cv: &mut dyn Canvas) {
        self.paint_status(cv, Some("Accent colour"));
        for (i, a) in ACCENTS.iter().enumerate() {
            let r = accent_rect(i);
            night::tile(cv, r.x0, r.y0, r.width(), r.height(), i == self.list_sel);
            // the accent, and under it the one that goes with it
            let x = r.center().x;
            night::orb(cv, x, r.y0 + 34, 17.0, accent::tint(a.main, 0.25), accent::shade(a.main, 0.9));
            night::orb(cv, x, r.y0 + 66, 6.5, accent::tint(a.second, 0.25), a.second);
        }
        let a = accent::now();
        paint_name(cv, a.name, if a.ambire { "Ambire colour" } else { "Extra colour" }, a.text);
        paint_soft_key(cv, "Use this colour");
    }

    fn paint_games(&self, cv: &mut dyn Canvas) {
        self.paint_status(cv, Some("Games"));
        for (i, icon) in [Icon::Maze, Icon::Snake, Icon::Car, Icon::Back].into_iter().enumerate() {
            let at = games_pos(i);
            night::tile(cv, at.x, at.y, TILE_W, TILE_H, i == self.list_sel);
            night::draw_icon(cv, icon, at.x + 36, at.y + 40, 1, 255);
        }
        let item = &GAMES_LIST[self.list_sel];
        paint_name(cv, item.name, item.sub, SKY);
        paint_soft_key(cv, "Select");
    }

    fn paint_snake(&self, cv: &mut dyn Canvas) {
        let mut buf = [0u8; 5];
        let score = number(self.snake.score, &mut buf);
        night::text(cv, Face::Text, "x  Snake", 8, 17, INK);
        let x = 232 - night::text_width(Face::Text, score);
        night::text(cv, Face::Text, score, x, 17, accent::now().text);
        self.snake.paint(cv);
        paint_soft_key(cv, if self.snake.over {
            "Press: again   Left: quit"
        } else if self.snake.paused {
            "Press: play   Left: quit"
        } else {
            "Press: pause"
        });
        if self.snake.over || self.snake.paused {
            // over the dimmed field
            night::fill(cv, SNAKE_X, SNAKE_Y, SNAKE_COLS * 8, SNAKE_ROWS * 8, (0, 0, 0), 150);
            let (title, c) = if self.snake.over { ("Game over", HEAT) } else { ("Paused", INK) };
            night::text_lit(cv, Face::Name, title, 120, 142, c);
            night::text_lit(cv, Face::Text, "Score", 120, 170, SKY);
            night::text_lit(cv, Face::Name, score, 120, 196, accent::now().text);
        }
    }
}

/// The whole screen as one shape: it paints straight onto the frame buffer
struct Frame<'a> {
    home: &'a Home,
}

impl<'a> Shape<'a> for Frame<'a> {
    fn bounds(&self) -> Rect {
        Rect::from_size(Offset::new(240, 320))
    }

    fn draw(&mut self, canvas: &mut dyn Canvas, _cache: &DrawingCache<'a>) {
        self.home.paint(canvas);
    }

    fn cleanup(&mut self, _cache: &DrawingCache<'a>) {}
}

impl<'a> ShapeClone<'a> for Frame<'a> {
    fn clone_at_bump<T>(self, bump: &'a T) -> Option<&'a mut dyn Shape<'a>>
    where
        T: LocalAllocLeakExt<'a>,
    {
        Some(bump.alloc_t()?.uninit.init(self))
    }
}
