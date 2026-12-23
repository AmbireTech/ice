//! Ambire boards, [ambire_joystick]: the home screen's finish, "Seven Night"
//! (2000s glass on Ambire Black: purple and blue light, volt glow).
//!
//! The glass, the light and the glow are computed here; the icons come from
//! res/ambire_night.bin, baked from the design by firmware/branding/home/bake.py. Coordinates are the panel's 240 x 320.

use super::super::fonts;
use super::ambire_skin::sqrt;
use crate::io::BinaryData;
use crate::trezorhal::uzlib::{ZlibInflate, UZLIB_WINDOW_SIZE};
use crate::ui::display::accent::{self, shade, tint, Rgb};
use crate::ui::display::{Color, Font};
use crate::ui::geometry::{Offset, Point, Rect};
use crate::ui::shape::{BitmapView, Canvas, Rgb565Canvas};

const W: i16 = 240;
const H: i16 = 320;

pub const INK: Rgb = (0xdc, 0xe2, 0xf2);
pub const HEAT: Rgb = (0xfe, 0x46, 0x48);
pub const AMBER: Rgb = (0xff, 0xd3, 0x4d);
/// The quiet sub-line
pub const SKY: Rgb = (0x9f, 0xb6, 0xff);
const WHITE: Rgb = (255, 255, 255);
const BLACK: Rgb = (0, 0, 0);

use accent::color;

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

fn mix(a: f32, b: f32, k: f32) -> f32 {
    a + (b - a) * k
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
        over(&mut self.c, &rgb_f(c), a);
        self.a = self.a * (1.0 - a) + a;
    }

    fn put(&self, cv: &mut dyn Canvas, x: i16, y: i16, share: f32) {
        if self.a <= 0.002 {
            return;
        }
        // most pixels are covered whole
        let k = if self.a > 0.999 { 1.0 } else { 1.0 / self.a };
        let v = |c: f32| (c * k).min(255.0) as u8;
        let a = self.a * share + (dither(x, y) - 0.5) * 0.03;
        blend(cv, x, y, (v(self.c[0]), v(self.c[1]), v(self.c[2])), a);
    }
}

// ---------------------------------------------------------------- wallpaper

/// Seven rays round a light: centre, colour, reach
type Burst = (f32, f32, [f32; 3], f32);

/// The two lights behind the glass, the chosen accent's
fn bursts() -> [Burst; 2] {
    let a = accent::now();
    [(180.0, 110.0, rgb_f(a.glow), 230.0), (30.0, 250.0, rgb_f(a.glow2), 150.0)]
}

fn rgb_f(c: Rgb) -> [f32; 3] {
    [c.0 as f32, c.1 as f32, c.2 as f32]
}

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

/// The wallpaper's colours for every second pixel of a row
type Row = [[f32; 3]; W as usize / 2];

/// Puts light on one pixel
#[inline(always)]
fn over(c: &mut [f32; 3], light: &[f32; 3], a: f32) {
    // written out: the firmware is built for size, which keeps loops
    c[0] += (light[0] - c[0]) * a;
    c[1] += (light[1] - c[1]) * a;
    c[2] += (light[2] - c[2]) * a;
}

/// Narrows the pixels `from..to` to those where v + step * i is over 0
fn above_zero(v: f32, step: f32, from: &mut i32, to: &mut i32) {
    if step.abs() < 1e-5 {
        if v <= 0.0 {
            *to = 0;
        }
    } else {
        let at = (-v / step).clamp(-1.0, 1000.0);
        if step > 0.0 {
            *from = (*from).max(at as i32);
        } else {
            *to = (*to).min(at as i32 + 1);
        }
    }
}

/// A row of the wallpaper. What a ray is made of changes evenly along a row,
/// so only the pixels a ray covers are visited, and adding is enough there.
fn wall_row(bursts: &[Burst; 2], y: f32, row: &mut Row) {
    const TOP: [f32; 3] = [34.0, 36.0, 44.0];
    const MID: [f32; 3] = [24.0, 26.0, 31.0];
    const END: [f32; 3] = [11.0, 12.0, 16.0];
    let f = y / H as f32;
    let (a, b, k) = if f < 0.6 { (TOP, MID, f / 0.6) } else { (MID, END, (f - 0.6) / 0.4) };
    *row = [[mix(a[0], b[0], k), mix(a[1], b[1], k), mix(a[2], b[2], k)]; W as usize / 2];
    for (cx, cy, light, reach) in bursts {
        let (dx, dy, far) = (1.0 - cx, y - cy, reach + 10.0);
        for (cos, sin, left) in RAYS {
            // at the row's first pixel, and the change to the next one
            let (along, along_d) = (dx * cos + dy * sin, 2.0 * cos);
            let (side, side_d) = (dy * cos - dx * sin, -2.0 * sin);
            // how far in from each side; soft by half a pixel
            let (l, l_d) = (side + along * left / far + 0.5, side_d + along_d * left / far);
            let (r, r_d) = (along * 20.0 / far - side + 0.5, along_d * 20.0 / far - side_d);
            let (mut from, mut to) = (0, W as i32 / 2);
            above_zero(along, along_d, &mut from, &mut to);
            above_zero(reach - along, -along_d, &mut from, &mut to);
            above_zero(l, l_d, &mut from, &mut to);
            above_zero(r, r_d, &mut from, &mut to);
            for i in from..to {
                let n = i as f32;
                let inside = (l + l_d * n).min(r + r_d * n).clamp(0.0, 1.0);
                let fade = (1.0 - (along + along_d * n) / reach).clamp(0.0, 1.0);
                over(&mut row[i as usize], light, 0.24 * fade * inside);
            }
        }
        let radius = reach * 0.68;
        let (r2, dy2) = (radius * radius, dy * dy);
        if dy2 < r2 {
            let half = sqrt(r2 - dy2) + 2.0;
            let from = (((cx - half) / 2.0) as i32).max(0);
            let to = (((cx + half) / 2.0) as i32 + 1).min(W as i32 / 2);
            for i in from..to {
                let dx = dx + 2.0 * i as f32;
                let glow = 1.0 - sqrt(dx * dx + dy2) / radius;
                if glow > 0.0 {
                    over(&mut row[i as usize], light, 0.5 * glow);
                }
            }
        }
    }
}

/// The status and soft key bars: black glass, a coloured edge towards the grid
pub const BAR_TOP: i16 = 22;
pub const BAR_BOTTOM: i16 = 292;

/// One row of a bar: what it does to the light under it, the same along the
/// row but for the streaks
struct BarRow {
    /// Under the streaks: how much light is left, and what is added
    keep: f32,
    add: [f32; 3],
    /// Where the streaks are on this row
    lean: f32,
    /// Over the streaks: white, then black
    gloss: f32,
    dark: f32,
}

impl BarRow {
    fn new(edge: Rgb, y: i16) -> Self {
        let top = y < BAR_TOP;
        let (row, h) = if top { (y, BAR_TOP) } else { (y - BAR_BOTTOM, H - BAR_BOTTOM) };
        let f = (row as f32 + 0.5) / h as f32;
        if row == if top { h - 1 } else { 0 } {
            let add = rgb_f(edge).map(|v| v * 0.95);
            // no streak is out there
            return Self { keep: 0.05, add, lean: -1000.0, gloss: 0.0, dark: 1.0 };
        }
        let k = mix(0.55, 0.78, f);
        let gloss = if f < 0.45 { 0.3 * (1.0 - f / 0.45) } else { 0.0 };
        let line = row == 1 || row == h - 2;
        Self {
            keep: 1.0 - k,
            add: [24.0 * k, 26.0 * k, 31.0 * k],
            lean: 2.5 + f * h as f32 * 0.6,
            gloss: if line { mix(gloss, 1.0, 0.45) } else { gloss },
            dark: if row == 0 || row == h - 1 { 0.4 } else { 1.0 },
        }
    }

    fn over(&self, c: &[f32; 3], x: i16) -> [f32; 3] {
        let u = x as f32 + self.lean;
        // diagonal streaks
        let mut streak = 0.0;
        for (a, b) in [(19.5, 41.5), (73.2, 83.0), (126.9, 165.9), (195.2, 207.4)] {
            if u > a - 0.5 && u < b + 0.5 {
                streak = 0.10 * ((u - a).min(b - u) + 0.5).min(1.0);
            }
        }
        // white over white
        let white = 1.0 - (1.0 - streak) * (1.0 - self.gloss);
        let (keep, white) = ((1.0 - white) * self.dark, 255.0 * white * self.dark);
        let ch = |i: usize| (c[i] * self.keep + self.add[i]) * keep + white;
        [ch(0), ch(1), ch(2)]
    }
}

/// Paints the wallpaper and the two bars into the home screen's image buffer,
/// and again at each step of the accent picker. The light is computed for every
/// 2 x 2 pixels, the dither for each.
pub fn paint_wallpaper(canvas: &mut Rgb565Canvas) {
    let lights = bursts();
    let edge = accent::now().second;
    let mut row: Row = [[0.0; 3]; W as usize / 2];
    for y in 0..H {
        if y & 1 == 0 {
            wall_row(&lights, y as f32 + 1.0, &mut row);
        }
        let bar = (y < BAR_TOP || y >= BAR_BOTTOM).then(|| BarRow::new(edge, y));
        let Some(out) = canvas.row_mut(y) else { return };
        // in 1/32: the dither is up to a step of the panel's colours, 8 or 4
        let whole = |c: &[f32; 3]| [(c[0] * 32.0) as i32, (c[1] * 32.0) as i32, (c[2] * 32.0) as i32];
        let dither = BAYER[(y & 3) as usize].map(|d| d as i32 * 2 + 1);
        for (i, (pair, light)) in out.chunks_exact_mut(2).zip(&row).enumerate() {
            let mut c = whole(light);
            for (k, out) in pair.iter_mut().enumerate() {
                let x = i * 2 + k;
                if let Some(bar) = &bar {
                    c = whole(&bar.over(light, x as i16));
                }
                let d = dither[x & 3];
                let top = |v: i32| v.min(255 * 32) as u16;
                *out = (top(c[0] + d * 8) >> 8) << 11
                    | (top(c[1] + d * 4) >> 7) << 5
                    | top(c[2] + d * 8) >> 8;
            }
        }
    }
}

// ---------------------------------------------------------------- glass

/// A tile, or a row of the settings: quiet glass, or lit from below when
/// the cursor is on it
pub fn tile(cv: &mut dyn Canvas, x: i16, y: i16, w: i16, h: i16, on: bool) {
    let (fx, fy, fw, fh) = (x as f32, y as f32, w as f32, h as f32);
    if !on {
        // dithered: so thin a layer would round to a tint of green
        let thin = |px, py| 0.055 + 0.035 * dither(px, py);
        for py in y..y + h {
            let alpha: [u8; 4] = core::array::from_fn(|px| (thin(px as i16, py) * 255.0 + 0.5) as u8);
            for px in x..x + w {
                let (i, j) = ((px - x).min(x + w - 1 - px), (py - y).min(y + h - 1 - py));
                if i > 0 && j > 0 && (i >= 7 || j >= 7) {
                    cv.blend_pixel(Point::new(px, py), Color::white(), alpha[(px & 3) as usize]);
                    continue;
                }
                let (out, inn) = if i < 7 && j < 7 {
                    (
                        cover(px, py, fx, fy, fw, fh, 6.5),
                        cover(px, py, fx + 1.0, fy + 1.0, fw - 2.0, fh - 2.0, 5.5),
                    )
                } else {
                    (1.0, 0.0)
                };
                blend(cv, px, py, WHITE, (out - inn) * 0.18 + inn * thin(px, py));
            }
        }
        return;
    }
    let volt = accent::now().main;
    let across = 72.0 / fw;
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
            if !near && !side {
                // the same layers as below, white, volt, white, as one
                let gx = ((px - x) as f32 + 0.5 - fw / 2.0) * across;
                let d2 = gx * gx + gy * gy;
                let glow = if d2 < 57.6 * 57.6 { 0.9 * (1.0 - sqrt(d2) / 57.6) } else { 0.0 };
                let a = 1.0 - (1.0 - body) * (1.0 - glow) * (1.0 - sheen);
                let k = glow * (1.0 - sheen) / a;
                blend(cv, px, py, accent::mix(WHITE, volt, k), a + (dither(px, py) - 0.5) * 0.03);
                continue;
            }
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
                let gx = ((px - x) as f32 + 0.5 - fw / 2.0) * across;
                l.add(WHITE, body);
                l.add(volt, 0.9 * (1.0 - sqrt(gx * gx + gy * gy) / 57.6));
                l.add(WHITE, sheen);
                l.add(WHITE, 0.8 * (box_ - inn));
                l.put(cv, px, py, box_);
            }
            blend(cv, px, py, BLACK, 0.55 * (out - box_));
        }
    }
}

/// The pill under a live link
pub fn live_mark(cv: &mut dyn Canvas, cx: i16, y: i16) {
    let c = accent::now().main;
    pill(cv, cx - 11, y, 22, 6, tint(c, 0.68), shade(c, 0.72), shade(c, 0.23), 0.6);
}

#[allow(clippy::too_many_arguments)]
fn pill(cv: &mut dyn Canvas, x: i16, y: i16, w: i16, h: i16, c0: Rgb, c1: Rgb, edge: Rgb, ea: f32) {
    let (fx, fy, fw, fh) = (x as f32, y as f32, w as f32, h as f32);
    for py in y..y + h {
        let f = ((py - y) as f32 + 0.5) / fh;
        let c = accent::mix(c0, c1, f);
        for px in x..x + w {
            let out = cover(px, py, fx, fy, fw, fh, fh / 2.0);
            let inn = cover(px, py, fx + 1.0, fy + 1.0, fw - 2.0, fh - 2.0, fh / 2.0 - 1.0);
            blend(cv, px, py, c, out);
            blend(cv, px, py, edge, (out - inn) * ea);
        }
    }
}

/// The side switch, its knob on the left or the right
pub fn switch(cv: &mut dyn Canvas, x: i16, y: i16, w: i16, h: i16, right: bool) {
    let a = accent::now();
    pill(cv, x, y, w, h, (0x12, 0x16, 0x24), (0x4a, 0x54, 0x70), WHITE, 0.5);
    let cx = if right { x + w - h / 2 } else { x + h / 2 };
    orb(cv, cx, y + h / 2, h as f32 / 2.0 - 2.5, tint(a.second, 0.55), a.deep);
}

/// An arrow to the left edge at row y, and a light on the edge: something is
/// there on the case
pub fn point_left(cv: &mut dyn Canvas, y: i16) {
    let c = accent::now().main;
    fill(cv, 0, y - 18, 4, 36, c, 255);
    for i in 0..16 {
        fill(cv, 10 + i, y - i, 1, 2 * i + 1, c, 255);
    }
    fill(cv, 26, y - 4, 34, 9, c, 255);
}

/// A glossy ball
pub fn orb(cv: &mut dyn Canvas, cx: i16, cy: i16, r: f32, c0: Rgb, c1: Rgb) {
    let n = r as i16 + 1;
    let (wide, high) = (1.0 / (r * r * 0.44), 1.0 / (r * r * 0.18));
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
            l.add(accent::mix(c0, c1, k.min(1.0)), 1.0);
            // light from the top, a glint in the middle of it
            let gloss = dx * dx * wide + (dy + r * 0.46) * (dy + r * 0.46) * high;
            if gloss < 1.0 {
                l.add(WHITE, 0.9 * ((-r * 0.05 - dy) / (r * 0.85)));
            }
            if r - d < 1.0 {
                l.add(BLACK, 0.45 * (1.0 - (r - d)));
            }
            l.put(cv, px, py, out);
        }
    }
}

/// Dark glass with a coloured frame, for the snake's field
pub fn field(cv: &mut dyn Canvas, x: i16, y: i16, w: i16, h: i16) {
    fill(cv, x, y, w, h, (8, 8, 14), 190);
    for r in [(x - 1, y - 1, w + 2, 1), (x - 1, y + h, w + 2, 1), (x - 1, y, 1, h), (x + w, y, 1, h)] {
        fill(cv, r.0, r.1, r.2, r.3, accent::now().second, 200);
    }
}

/// A bead of the snake, 7 x 7
pub fn bead(cv: &mut dyn Canvas, x: i16, y: i16, head: bool) {
    let volt = accent::now().main;
    let (hi, body, lo) = if head {
        (WHITE, tint(volt, 0.66), volt)
    } else {
        (tint(volt, 0.57), volt, shade(volt, 0.72))
    };
    fill(cv, x + 1, y, 5, 1, hi, 255);
    fill(cv, x, y + 1, 7, 1, hi, 255);
    fill(cv, x, y + 2, 7, 3, body, 255);
    fill(cv, x, y + 5, 7, 1, lo, 255);
    fill(cv, x + 1, y + 6, 5, 1, lo, 255);
}

// ---------------------------------------------------------------- artwork

static ART: &[u8] = include_bytes!("../res/ambire_night.bin");

/// The icons, in the file's order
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
    Car,
    Lock,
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

/// The device's fonts, as on Trezor's screens
#[derive(Clone, Copy)]
pub enum Face {
    /// Names, and what a page says
    Name,
    /// Everything smaller
    Text,
}

impl Face {
    fn font(self) -> Font {
        match self {
            Face::Name => fonts::FONT_DEMIBOLD,
            Face::Text => fonts::FONT_SUB,
        }
    }
}

pub fn text_width(face: Face, s: &str) -> i16 {
    face.font().text_width(s)
}

/// Draws `s` from `x`, standing on `y`
pub fn text(cv: &mut dyn Canvas, face: Face, s: &str, x: i16, y: i16, c: Rgb) {
    text_alpha(cv, face, s, x, y, c, 255);
}

fn text_alpha(cv: &mut dyn Canvas, face: Face, s: &str, x: i16, y: i16, c: Rgb, alpha: u8) {
    let font = face.font();
    font.with_glyph_data(|data| {
        let mut x = x;
        let mut prev: Option<char> = None;
        for ch in s.chars() {
            x += prev.map_or(0, |p| font.get_kerning(p, ch).into());
            let glyph = data.get_glyph(ch);
            let bitmap = glyph.bitmap();
            let at = Point::new(x + glyph.bearing_x, y - glyph.bearing_y);
            let view = BitmapView::new(&bitmap).with_fg(color(c)).with_alpha(alpha);
            cv.blend_bitmap(Rect::from_top_left_and_size(at, bitmap.size()), view);
            x += glyph.adv;
            prev = Some(ch);
        }
    });
}

/// Centred on `x`, with a soft shadow, for text straight on the wallpaper
pub fn text_lit(cv: &mut dyn Canvas, face: Face, s: &str, x: i16, y: i16, c: Rgb) {
    let left = x - text_width(face, s) / 2;
    for (dx, dy) in [(-1, 0), (1, 0), (0, -1), (0, 2)] {
        text_alpha(cv, face, s, left + dx, y + dy, BLACK, 90);
    }
    text(cv, face, s, left, y, c);
}

/// `s`, or as much of its start as fits `width`
pub fn fit(face: Face, s: &str, width: i16) -> &str {
    face.font().longest_prefix_break_words(width, s)
}
