//! Ambire boards, [ambire_joystick]: the home screen's finish, "Seven Night"
//! (2000s glass on Ambire Black: purple and blue light, volt glow).
//!
//! The glass, the light and the glow are computed here; the icons and the text
//! come from res/ambire_night.bin, baked from the design by
//! firmware/branding/home/bake.py. Coordinates are the panel's 240 x 320.

use crate::io::BinaryData;
use crate::trezorhal::uzlib::{ZlibInflate, UZLIB_WINDOW_SIZE};
use crate::ui::display::Color;
use crate::ui::geometry::{Offset, Point, Rect};
use crate::ui::shape::{Canvas, Rgb565Canvas};

const W: i16 = 240;
const H: i16 = 320;

pub type Rgb = (u8, u8, u8);

pub const INK: Rgb = (0xdc, 0xe2, 0xf2);
pub const VOLT: Rgb = (0xd7, 0xff, 0x00);
pub const HEAT: Rgb = (0xfe, 0x46, 0x48);
pub const AMBER: Rgb = (0xff, 0xd3, 0x4d);
/// The quiet sub-line
pub const SKY: Rgb = (0x9f, 0xb6, 0xff);
const VIOLET: Rgb = (175, 80, 255);
const WHITE: Rgb = (255, 255, 255);
const BLACK: Rgb = (0, 0, 0);

fn color(c: Rgb) -> Color {
    Color::rgb(c.0, c.1, c.2)
}

fn rect(x: i16, y: i16, w: i16, h: i16) -> Rect {
    Rect::from_top_left_and_size(Point::new(x, y), Offset::new(w, h))
}

pub fn fill(cv: &mut dyn Canvas, x: i16, y: i16, w: i16, h: i16, c: Rgb, a: u8) {
    cv.fill_rect(rect(x, y, w, h), color(c), a);
}

fn blend(cv: &mut dyn Canvas, x: i16, y: i16, c: Rgb, a: f32) {
    if a > 0.0 {
        cv.blend_pixel(Point::new(x, y), color(c), (a * 255.0 + 0.5).min(255.0) as u8);
    }
}

// ---------------------------------------------------------------- arithmetic

const BAYER: [[u8; 4]; 4] = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]];

/// 0..1, a different share for each pixel of a 4 x 4 block: hides the steps of
/// the panel's 5- and 6-bit colours
fn dither(x: i16, y: i16) -> f32 {
    (BAYER[(y & 3) as usize][(x & 3) as usize] as f32 + 0.5) / 16.0
}

/// Square root to about 0.1 %, plenty for a pixel's distance (core has none)
fn sqrt(v: f32) -> f32 {
    if v <= 0.0 {
        return 0.0;
    }
    let r = f32::from_bits((v.to_bits() >> 1) + 0x1fbb_4f2e);
    0.5 * (r + v / r)
}

fn mix(a: f32, b: f32, k: f32) -> f32 {
    a + (b - a) * k
}

fn mix_rgb(a: Rgb, b: Rgb, k: f32) -> Rgb {
    let m = |a: u8, b: u8| mix(a as f32, b as f32, k) as u8;
    (m(a.0, b.0), m(a.1, b.1), m(a.2, b.2))
}

/// How much of the pixel (px, py) a rounded box covers, 0..1
fn cover(px: i16, py: i16, x: f32, y: f32, w: f32, h: f32, r: f32) -> f32 {
    let (cx, cy) = (px as f32 + 0.5 - x, py as f32 + 0.5 - y);
    // the distance in from the nearest side, on each axis
    let ix = cx.min(w - cx);
    let iy = cy.min(h - cy);
    let d = if ix < r && iy < r {
        let (dx, dy) = (r - ix, r - iy);
        r - sqrt(dx * dx + dy * dy)
    } else {
        ix.min(iy)
    };
    (d + 0.5).clamp(0.0, 1.0)
}

/// Translucent layers stacked for one pixel, so it is blended only once
struct Layers {
    c: [f32; 3],
    a: f32,
}

impl Layers {
    fn new() -> Self {
        Self { c: [0.0; 3], a: 0.0 }
    }

    /// Puts a layer on top
    fn add(&mut self, c: Rgb, a: f32) {
        let a = a.clamp(0.0, 1.0);
        for (acc, v) in self.c.iter_mut().zip([c.0, c.1, c.2]) {
            *acc = *acc * (1.0 - a) + v as f32 * a;
        }
        self.a = self.a * (1.0 - a) + a;
    }

    fn put(&self, cv: &mut dyn Canvas, x: i16, y: i16, share: f32) {
        if self.a <= 0.002 {
            return;
        }
        let v = |c: f32| (c / self.a).min(255.0) as u8;
        let a = self.a * share + (dither(x, y) - 0.5) * 0.03;
        blend(cv, x, y, (v(self.c[0]), v(self.c[1]), v(self.c[2])), a);
    }
}

// ---------------------------------------------------------------- wallpaper

/// Seven rays round a light: centre, colour, reach
const BURSTS: [(f32, f32, [f32; 3], f32); 2] = [
    (180.0, 110.0, [120.0, 40.0, 255.0], 230.0),
    (30.0, 250.0, [56.0, 113.0, 255.0], 150.0),
];
/// Each ray's direction (cos, sin of k 2pi/7) and the slope of its left side
const RAYS: [(f32, f32, f32); 7] = [
    (0.62349, 0.78183, 20.0),
    (-0.22252, 0.97493, 28.41),
    (-0.90097, 0.43388, 29.09),
    (-0.90097, -0.43388, 21.41),
    (-0.22252, -0.97493, 12.43),
    (0.62349, -0.78183, 10.41),
    (1.0, 0.0, 17.21),
];

fn wall(x: f32, y: f32) -> [f32; 3] {
    const TOP: [f32; 3] = [34.0, 36.0, 44.0];
    const MID: [f32; 3] = [24.0, 26.0, 31.0];
    const END: [f32; 3] = [11.0, 12.0, 16.0];
    let f = y / H as f32;
    let (a, b, k) = if f < 0.6 { (TOP, MID, f / 0.6) } else { (MID, END, (f - 0.6) / 0.4) };
    let mut c = [mix(a[0], b[0], k), mix(a[1], b[1], k), mix(a[2], b[2], k)];
    for (cx, cy, light, reach) in BURSTS {
        let (dx, dy) = (x - cx, y - cy);
        let mut over = |a: f32| {
            for (c, l) in c.iter_mut().zip(light) {
                *c = mix(*c, l, a);
            }
        };
        for (cos, sin, left) in RAYS {
            let along = dx * cos + dy * sin;
            if along <= 0.0 || along >= reach {
                continue;
            }
            let side = dy * cos - dx * sin;
            let far = reach + 10.0;
            // soft by half a pixel at each side
            let inside = (side + along * left / far).min(along * 20.0 / far - side) + 0.5;
            over(0.24 * (1.0 - along / reach) * inside.clamp(0.0, 1.0));
        }
        let glow = 1.0 - sqrt(dx * dx + dy * dy) / (reach * 0.68);
        if glow > 0.0 {
            over(0.5 * glow);
        }
    }
    c
}

/// The status and soft key bars: black glass, a violet edge towards the grid
pub const BAR_TOP: i16 = 22;
pub const BAR_BOTTOM: i16 = 292;

fn glass_bar(c: &mut [f32; 3], x: i16, y: i16) {
    let top = y < BAR_TOP;
    let (row, h) = if top { (y, BAR_TOP) } else { (y - BAR_BOTTOM, H - BAR_BOTTOM) };
    let mut over = |l: [f32; 3], a: f32| {
        for (c, l) in c.iter_mut().zip(l) {
            *c = mix(*c, l, a);
        }
    };
    const LIGHT: [f32; 3] = [255.0; 3];
    if row == if top { h - 1 } else { 0 } {
        over([175.0, 80.0, 255.0], 0.95);
        return;
    }
    let f = (row as f32 + 0.5) / h as f32;
    over([24.0, 26.0, 31.0], mix(0.55, 0.78, f));
    // diagonal streaks
    let u = x as f32 + 2.5 + f * h as f32 * 0.6;
    for (a, b) in [(19.5, 41.5), (73.2, 83.0), (126.9, 165.9), (195.2, 207.4)] {
        over(LIGHT, 0.10 * ((u - a).min(b - u) + 0.5).clamp(0.0, 1.0));
    }
    if f < 0.45 {
        over(LIGHT, 0.3 * (1.0 - f / 0.45));
    }
    if row == 0 || row == h - 1 {
        over([0.0; 3], 0.6);
    } else if row == 1 || row == h - 2 {
        over(LIGHT, 0.45);
    }
}

/// Paints the wallpaper and the two bars into the home screen's image buffer,
/// once. The light is computed for every 2 x 2 pixels, the dither for each.
pub fn paint_wallpaper(canvas: &mut Rgb565Canvas) {
    let put = |canvas: &mut Rgb565Canvas, x: i16, y: i16, c: &[f32; 3]| {
        let d = dither(x, y);
        let ch = |v: f32, step: f32| (v + d * step).min(255.0) as u8;
        let c = Color::rgb(ch(c[0], 8.0), ch(c[1], 4.0), ch(c[2], 8.0));
        canvas.draw_pixel(Point::new(x, y), c);
    };
    for by in (0..H).step_by(2) {
        for bx in (0..W).step_by(2) {
            let base = wall(bx as f32 + 1.0, by as f32 + 1.0);
            for (x, y) in [(bx, by), (bx + 1, by), (bx, by + 1), (bx + 1, by + 1)] {
                let mut c = base;
                if y < BAR_TOP || y >= BAR_BOTTOM {
                    glass_bar(&mut c, x, y);
                }
                put(canvas, x, y, &c);
            }
        }
    }
}

// ---------------------------------------------------------------- glass

/// A tile, or a row of the settings: quiet glass, or lit volt from below when
/// the cursor is on it
pub fn tile(cv: &mut dyn Canvas, x: i16, y: i16, w: i16, h: i16, on: bool) {
    let (fx, fy, fw, fh) = (x as f32, y as f32, w as f32, h as f32);
    if !on {
        for py in y..y + h {
            for px in x..x + w {
                let (i, j) = ((px - x).min(x + w - 1 - px), (py - y).min(y + h - 1 - py));
                let (out, inn) = if i < 7 && j < 7 {
                    (
                        cover(px, py, fx, fy, fw, fh, 6.5),
                        cover(px, py, fx + 1.0, fy + 1.0, fw - 2.0, fh - 2.0, 5.5),
                    )
                } else {
                    (1.0, if i == 0 || j == 0 { 0.0 } else { 1.0 })
                };
                // dithered: so thin a layer would round to a tint of green
                blend(cv, px, py, WHITE, (out - inn) * 0.18 + inn * (0.055 + 0.035 * dither(px, py)));
            }
        }
        return;
    }
    for py in y - 1..y + h + 1 {
        let f = ((py - y) as f32 + 0.5) / fh;
        // the glass's own light, down the tile
        let body = if f < 0.5 { mix(0.34, 0.10, f * 2.0) } else { mix(0.10, 0.06, f * 2.0 - 1.0) };
        let sheen = 0.4 * (1.0 - f / 0.45).max(0.0);
        // the glow's distance, as on a 72 x 80 tile whatever the size
        let gy = 84.0 - f * 80.0;
        for px in x - 1..x + w + 1 {
            let near = py < y + 7 || py >= y + h - 7;
            let side = px < x + 2 || px >= x + w - 2;
            let (out, box_, inn) = if near || side {
                (
                    cover(px, py, fx - 1.0, fy - 1.0, fw + 2.0, fh + 2.0, 7.5),
                    cover(px, py, fx, fy, fw, fh, 6.5),
                    cover(px, py, fx + 1.0, fy + 1.0, fw - 2.0, fh - 2.0, 5.5),
                )
            } else {
                (1.0, 1.0, 1.0)
            };
            let mut l = Layers::new();
            if box_ > 0.0 {
                let gx = ((px - x) as f32 + 0.5 - fw / 2.0) * 72.0 / fw;
                l.add(WHITE, body);
                l.add(VOLT, 0.9 * (1.0 - sqrt(gx * gx + gy * gy) / 57.6));
                l.add(WHITE, sheen);
                l.add(WHITE, 0.8 * (box_ - inn));
                l.put(cv, px, py, box_);
            }
            blend(cv, px, py, BLACK, 0.55 * (out - box_));
        }
    }
}

/// The volt pill under a live link
pub fn live_mark(cv: &mut dyn Canvas, cx: i16, y: i16) {
    pill(cv, cx - 11, y, 22, 6, (0xf4, 0xff, 0xb0), (0x9a, 0xb8, 0x00), (50, 60, 0), 0.6);
}

#[allow(clippy::too_many_arguments)]
fn pill(cv: &mut dyn Canvas, x: i16, y: i16, w: i16, h: i16, c0: Rgb, c1: Rgb, edge: Rgb, ea: f32) {
    let (fx, fy, fw, fh) = (x as f32, y as f32, w as f32, h as f32);
    for py in y..y + h {
        let f = ((py - y) as f32 + 0.5) / fh;
        let c = mix_rgb(c0, c1, f);
        for px in x..x + w {
            let out = cover(px, py, fx, fy, fw, fh, fh / 2.0);
            let inn = cover(px, py, fx + 1.0, fy + 1.0, fw - 2.0, fh - 2.0, fh / 2.0 - 1.0);
            blend(cv, px, py, c, out);
            blend(cv, px, py, edge, (out - inn) * ea);
        }
    }
}

/// The side switch, 52 x 20, its purple knob on the left or the right
pub fn switch(cv: &mut dyn Canvas, x: i16, y: i16, right: bool) {
    pill(cv, x, y, 52, 20, (0x12, 0x16, 0x24), (0x4a, 0x54, 0x70), WHITE, 0.5);
    let cx = x + if right { 42 } else { 10 };
    orb(cv, cx, y + 10, 7.5, (0xd6, 0xb6, 0xff), (0x60, 0x00, 0xff));
}

/// A glossy ball
pub fn orb(cv: &mut dyn Canvas, cx: i16, cy: i16, r: f32, c0: Rgb, c1: Rgb) {
    let n = r as i16 + 1;
    for py in cy - n..cy + n {
        for px in cx - n..cx + n {
            let (dx, dy) = ((px - cx) as f32 + 0.5, (py - cy) as f32 + 0.5);
            let d = sqrt(dx * dx + dy * dy);
            let out = (r - d + 0.5).clamp(0.0, 1.0);
            if out <= 0.0 {
                continue;
            }
            let ly = dy + r * 0.2;
            let k = sqrt(dx * dx + ly * ly) / r;
            let mut l = Layers::new();
            l.add(mix_rgb(c0, c1, k.min(1.0)), 1.0);
            // light from the top, a glint in the middle of it
            let gloss = (dx * dx) / (r * r * 0.44) + (dy + r * 0.46) * (dy + r * 0.46) / (r * r * 0.18);
            if gloss < 1.0 {
                l.add(WHITE, 0.9 * ((-r * 0.05 - dy) / (r * 0.85)));
            }
            l.add(BLACK, 0.45 * (1.0 - (r - d).clamp(0.0, 1.0)));
            l.put(cv, px, py, out);
        }
    }
}

/// A window of glass with a white page in it, over a dimmed screen
pub fn dialog(cv: &mut dyn Canvas, icon: Option<Icon>, title: &str, sub: &str) {
    let (x, y, w, h) = (20, 104, 200, 108);
    window(cv, x, y, w, h, "Ambire Ice");
    let (tx, th) = if let Some(icon) = icon {
        draw_icon(cv, icon, x + 28, y + 50, 2, 255);
        (x + 46, y + 47)
    } else {
        (x + 16, y + 47)
    };
    text(cv, Face::Bold, title, tx, th, (0x1a, 0x3e, 0x8a));
    text(cv, Face::Text, sub, tx, th + 17, (0x33, 0x33, 0x33));
    // the OK button
    let (bx, by) = (x + w - 76, y + h - 30);
    pill_box(cv, bx, by, 62, 20, (0x28, 0x8c, 0xe6), (0xf4, 0xf4, 0xf4), (0xd2, 0xd2, 0xd2));
    text_centered(cv, Face::Text, "OK", bx + 31, by + 14, BLACK);
}

/// The dialog's small sister, for a paused game
pub fn notice(cv: &mut dyn Canvas, title: &str) {
    window(cv, 50, 126, 140, 62, "Snake");
    text_centered(cv, Face::Bold, title, 120, 171, (0x1a, 0x3e, 0x8a));
}

fn window(cv: &mut dyn Canvas, x: i16, y: i16, w: i16, h: i16, caption: &str) {
    fill(cv, 0, 0, W, H, BLACK, 90);
    for (i, a) in [(4, 25), (3, 35), (2, 50), (1, 80)] {
        // its shadow
        fill(cv, x - i, y + 6 - i, w + 2 * i, h - 6 + 2 * i, BLACK, a);
    }
    for py in y..y + h {
        let f = ((py - y) as f32 + 0.5) / h as f32;
        for px in x..x + w {
            let page = px > x + 7 && px < x + w - 8 && py > y + 24 && py < y + h - 8;
            if page {
                continue;
            }
            let out = cover(px, py, x as f32, y as f32, w as f32, h as f32, 7.0);
            if out <= 0.0 {
                continue;
            }
            let i = (px - x).min(x + w - 1 - px).min(py - y).min(y + h - 1 - py);
            let mut l = Layers::new();
            l.add((40, 30, 70), mix(0.88, 0.95, f));
            let u = (px - x) as f32 / w as f32 + f * 0.32;
            for (a, b) in [(0.08, 0.17), (0.3, 0.34), (0.52, 0.68), (0.8, 0.85)] {
                if u > a && u < b {
                    l.add(WHITE, 0.10);
                }
            }
            l.add(WHITE, 0.3 * (1.0 - f / 0.45));
            if i == 0 {
                l.add(BLACK, 0.6);
            } else if i == 1 {
                l.add(VIOLET, 0.8);
            }
            l.put(cv, px, py, out);
        }
    }
    fill(cv, x + 8, y + 25, w - 16, h - 33, WHITE, 255);
    text(cv, Face::Bold, caption, x + 10, y + 17, INK);
    // the close button: red glass, two shades
    fill(cv, x + w - 38, y + 1, 32, 8, (0xe0, 0x80, 0x6a), 255);
    fill(cv, x + w - 38, y + 9, 32, 8, (0xc4, 0x34, 0x1c), 255);
    for i in 0..8 {
        for px in [x + w - 26 + i, x + w - 19 - i] {
            fill(cv, px, y + 5 + i, 2, 1, WHITE, 255);
        }
    }
}

#[allow(clippy::too_many_arguments)]
fn pill_box(cv: &mut dyn Canvas, x: i16, y: i16, w: i16, h: i16, edge: Rgb, c0: Rgb, c1: Rgb) {
    fill(cv, x + 1, y, w - 2, h, edge, 255);
    fill(cv, x, y + 1, w, h - 2, edge, 255);
    fill(cv, x + 1, y + 1, w - 2, h / 2 - 1, c0, 255);
    fill(cv, x + 1, y + h / 2, w - 2, h / 2 - 1, c1, 255);
}

/// Dark glass with a violet frame, for the snake's field
pub fn field(cv: &mut dyn Canvas, x: i16, y: i16, w: i16, h: i16) {
    fill(cv, x, y, w, h, (8, 8, 14), 190);
    for r in [(x - 1, y - 1, w + 2, 1), (x - 1, y + h, w + 2, 1), (x - 1, y, 1, h), (x + w, y, 1, h)] {
        fill(cv, r.0, r.1, r.2, r.3, VIOLET, 200);
    }
}

/// A bead of the snake, 7 x 7
pub fn bead(cv: &mut dyn Canvas, x: i16, y: i16, head: bool) {
    let (hi, body, lo) = if head {
        (WHITE, (0xf2, 0xff, 0xa8), VOLT)
    } else {
        ((0xf0, 0xff, 0x90), VOLT, (0x9a, 0xb8, 0x00))
    };
    fill(cv, x + 1, y, 5, 1, hi, 255);
    fill(cv, x, y + 1, 7, 1, hi, 255);
    fill(cv, x, y + 2, 7, 3, body, 255);
    fill(cv, x, y + 5, 7, 1, lo, 255);
    fill(cv, x + 1, y + 6, 5, 1, lo, 255);
}

// ---------------------------------------------------------------- artwork

static ART: &[u8] = include_bytes!("../res/ambire_night.bin");

/// The icons, in the file's order; after them the three fonts
#[derive(Clone, Copy, PartialEq)]
pub enum Icon {
    Wallet,
    Bluetooth,
    Air,
    Games,
    Settings,
    Maze,
    Snake,
    Back,
    Lock,
}

#[derive(Clone, Copy)]
pub enum Face {
    /// 20 px, only the letters of the names
    Name = 9,
    Bold = 10,
    Text = 11,
}

fn u16_at(at: usize) -> usize {
    ART[at] as usize | (ART[at + 1] as usize) << 8
}

/// Draws an icon centred on (cx, cy), at 1/`shrink` of its size (1, 2 or 4)
pub fn draw_icon(cv: &mut dyn Canvas, icon: Icon, cx: i16, cy: i16, shrink: usize, alpha: u8) {
    const MAX: usize = 56;
    let at = u16_at(icon as usize * 2);
    let (w, h, colours) = (ART[at] as usize, ART[at + 1] as usize, ART[at + 2] as usize);
    let pal = at + 3;
    let data: &'static [u8] = &ART[pal + 3 * colours..];
    let mut window = [0u8; UZLIB_WINDOW_SIZE];
    let mut inflate = ZlibInflate::new(BinaryData::from(data), 0, &mut window);
    let (x0, y0) = (cx - (w / shrink / 2) as i16, cy - (h / shrink / 2) as i16);
    // the sum of each output pixel's inputs, colours weighed by their alpha
    let mut sums = [[0u32; 4]; MAX];
    for row in 0..h {
        let mut line = [0u8; MAX];
        if inflate.read(&mut line[..w]).is_err() {
            return; // cannot happen: the artwork is in the firmware, and tested
        }
        for (x, &i) in line[..w].iter().enumerate() {
            let p = pal + 3 * i as usize;
            let (c, a) = (Color::from_u16(u16_at(p) as u16), ART[p + 2] as u32);
            let s = &mut sums[x / shrink];
            s[0] += c.r() as u32 * a;
            s[1] += c.g() as u32 * a;
            s[2] += c.b() as u32 * a;
            s[3] += a;
        }
        if row % shrink == shrink - 1 {
            for (x, s) in sums[..w / shrink].iter_mut().enumerate() {
                if s[3] > 0 {
                    let c = ((s[0] / s[3]) as u8, (s[1] / s[3]) as u8, (s[2] / s[3]) as u8);
                    let a = s[3] / (shrink * shrink) as u32 * alpha as u32 / 255;
                    cv.blend_pixel(Point::new(x0 + x as i16, y0 + (row / shrink) as i16), color(c), a as u8);
                }
                *s = [0; 4];
            }
        }
    }
}

// ---------------------------------------------------------------- text

/// A glyph's record in the font: where it starts, or the question mark's
fn glyph(face: Face, ch: char) -> (usize, usize) {
    let at = u16_at(face as usize * 2);
    let i = match ch as u32 {
        c @ 32..=126 => c as usize - 32,
        _ => '?' as usize - 32,
    };
    (at + 2 + i * 7, at + 2 + 95 * 7)
}

pub fn text_width(face: Face, s: &str) -> i16 {
    let w: i32 = s.chars().map(|c| ART[glyph(face, c).0 + 4] as i32).sum();
    ((w + 4) / 8) as i16
}

/// Draws `s` from `x`, standing on `y`
pub fn text(cv: &mut dyn Canvas, face: Face, s: &str, x: i16, y: i16, c: Rgb) {
    text_alpha(cv, face, s, x, y, c, 255);
}

fn text_alpha(cv: &mut dyn Canvas, face: Face, s: &str, x: i16, y: i16, c: Rgb, alpha: u32) {
    let mut pen = x as i32 * 8;
    for ch in s.chars() {
        let (g, bits) = glyph(face, ch);
        let (w, h) = (ART[g] as usize, ART[g + 1] as i16);
        let gx = ((pen + 4) / 8) as i16 + ART[g + 2] as i8 as i16;
        let gy = y - ART[g + 3] as i8 as i16;
        let data = bits + u16_at(g + 5);
        for row in 0..h {
            for col in 0..w {
                let b = ART[data + row as usize * w.div_ceil(2) + col / 2];
                let v = if col % 2 == 0 { b >> 4 } else { b & 15 };
                if v > 0 {
                    let a = v as u32 * 17 * alpha / 255;
                    cv.blend_pixel(Point::new(gx + col as i16, gy + row), color(c), a as u8);
                }
            }
        }
        pen += ART[g + 4] as i32;
    }
}

/// Centred on `x`, with a soft shadow, for text straight on the wallpaper
pub fn text_lit(cv: &mut dyn Canvas, face: Face, s: &str, x: i16, y: i16, c: Rgb) {
    let left = x - text_width(face, s) / 2;
    for (dx, dy) in [(-1, 0), (1, 0), (0, -1), (0, 1), (0, 2)] {
        text_alpha(cv, face, s, left + dx, y + dy, BLACK, 90);
    }
    text(cv, face, s, left, y, c);
}

pub fn text_centered(cv: &mut dyn Canvas, face: Face, s: &str, x: i16, y: i16, c: Rgb) {
    text(cv, face, s, x - text_width(face, s) / 2, y, c);
}

/// `s`, or as much of its start as fits `width`
pub fn fit(face: Face, s: &str, width: i16) -> &str {
    let mut end = s.len();
    while text_width(face, &s[..end]) > width {
        end = s[..end].char_indices().next_back().map_or(0, |(i, _)| i);
    }
    s[..end].trim_end()
}
