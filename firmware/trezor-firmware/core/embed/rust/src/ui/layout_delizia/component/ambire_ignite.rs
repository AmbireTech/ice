//! Ambire boards, [ambire_branding]: press and hold to confirm. Ambire's
//! faceted flame stands unlit over a small ember. While it is held, light
//! climbs through its facets and the seven rays round it come on one after
//! another; the seventh ray is the end of the hold: they shoot outwards and
//! everything fades to black.
//!
//! `HoldToConfirm` keeps the timing and the touches; this only draws.
//! The facets are baked by firmware/branding/home/bake.py.

use without_alloc::alloc::LocalAllocLeakExt;

use super::ambire_skin::sqrt;
use crate::io::BinaryData;
use crate::trezorhal::uzlib::{ZlibInflate, UZLIB_WINDOW_SIZE};
use crate::ui::display::accent::{self, Rgb};
use crate::ui::display::Color;
use crate::ui::geometry::{Offset, Point, Rect};
use crate::ui::shape::{Canvas, DrawingCache, Renderer, Shape, ShapeClone};

/// What takes the finger
pub const SIZE: Offset = Offset::new(120, 140);

/// Width, height, then a byte per pixel, raw deflate: alpha in the high half,
/// the facet's light in the low one
static FLAME: &[u8] = include_bytes!("../res/ambire_ignite.bin");
const MAX_W: usize = 80;

/// The hold, as `HoldToConfirmAnim` times it [s]
const START: f32 = 0.1;
const HELD: f32 = 2.0;
const END: f32 = 2.2;

/// The rays' directions, from the top clockwise
const RAYS: [(f32, f32); 7] = [
    (0.0, -1.0),
    (0.78183, -0.62349),
    (0.97493, 0.22252),
    (0.43388, 0.90097),
    (-0.43388, 0.90097),
    (-0.97493, 0.22252),
    (-0.78183, -0.62349),
];
/// From the flame's middle to a ray, and a ray's length [px]
const RAY_FROM: f32 = 74.0;
const RAY_LEN: f32 = 20.0;

const UNLIT: Rgb = (0x74, 0x7c, 0x9c);
/// At rest the foot of the flame glows this far up, of its height
const EMBER: f32 = 0.30;
const WHITE: Rgb = (255, 255, 255);

struct Ignite {
    center: Point,
    /// Seconds held, 0 at rest
    t: f32,
    color: Rgb,
}

pub fn render<'s>(target: &mut impl Renderer<'s>, center: Point, t: f32, color: Color) {
    let c = accent::paint(color);
    target.render_shape(Ignite {
        center,
        t,
        color: (c.r(), c.g(), c.b()),
    });
}

/// A wave between -1 and 1, one for each step of `v`
fn wave(v: f32) -> f32 {
    let v = v - (v as i32) as f32;
    // a parabola each way, near enough a sine
    if v < 0.5 {
        let u = v * 4.0 - 1.0;
        1.0 - u * u
    } else {
        let u = v * 4.0 - 3.0;
        u * u - 1.0
    }
}

fn dot(cv: &mut dyn Canvas, x: i16, y: i16, c: Rgb, a: f32) {
    if a > 0.004 {
        cv.blend_pixel(Point::new(x, y), accent::color(c), (a * 255.0).min(255.0) as u8);
    }
}

impl Ignite {
    fn flame(&self, cv: &mut dyn Canvas, held: f32, fade: f32) {
        let (w, h) = (FLAME[0] as usize, FLAME[1] as usize);
        let mut window = [0u8; UZLIB_WINDOW_SIZE];
        let mut inflate = ZlibInflate::new(BinaryData::from(&FLAME[2..]), 0, &mut window);
        let (x0, y0) = (self.center.x - w as i16 / 2, self.center.y - h as i16 / 2);
        // the light's height
        let level = EMBER + (1.08 - EMBER) * held;
        let burning = held > 0.0;
        for row in 0..h {
            let mut line = [0u8; MAX_W];
            if inflate.read(&mut line[..w]).is_err() {
                return; // cannot happen: the artwork is in the firmware
            }
            let up = h as f32 * level - (h - row) as f32;
            for (x, &px) in line[..w].iter().enumerate() {
                if px >> 4 == 0 {
                    continue;
                }
                let facet = 0.62 + 0.38 * (px & 15) as f32 / 15.0;
                let cold = accent::shade(UNLIT, facet * 0.62);
                // how far under the light's edge, which laps at the facets
                let lap = if burning {
                    3.5 * wave(x as f32 / 31.0 + self.t * 1.3 + 9.0)
                        + 2.0 * wave(x as f32 / 13.0 + 40.0 - self.t * 2.1)
                } else {
                    2.0 * wave(x as f32 / 40.0)
                };
                let under = up + lap;
                let lit = if burning {
                    (under / 3.0 + 0.5).clamp(0.0, 1.0)
                } else {
                    // no edge: a glow that dies away upwards
                    (under / (h as f32 * EMBER)).clamp(0.0, 1.0)
                };
                let c = if lit > 0.0 {
                    // white-hot at the edge while it climbs
                    let heat = if burning { 0.8 * (1.0 - under / 16.0).clamp(0.0, 1.0) } else { 0.0 };
                    let hot = accent::mix(accent::shade(self.color, facet), WHITE, heat);
                    accent::mix(cold, hot, lit)
                } else {
                    cold
                };
                let a = (px >> 4) as f32 / 15.0 * fade;
                dot(cv, x0 + x as i16, y0 + row as i16, c, a);
            }
        }
    }

    /// A round-ended line of light, thinner towards its far end
    fn ray(&self, cv: &mut dyn Canvas, dir: (f32, f32), from: f32, to: f32, c: Rgb, a: f32) {
        let (cx, cy) = (self.center.x as f32, self.center.y as f32);
        let (ax, ay) = (cx + dir.0 * from, cy + dir.1 * from);
        let (bx, by) = (cx + dir.0 * to, cy + dir.1 * to);
        let len = (to - from).max(0.1);
        let screen = crate::ui::constant::screen();
        let x0 = (ax.min(bx) as i16 - 4).max(screen.x0);
        let x1 = (ax.max(bx) as i16 + 5).min(screen.x1);
        let y0 = (ay.min(by) as i16 - 4).max(screen.y0);
        let y1 = (ay.max(by) as i16 + 5).min(screen.y1);
        for y in y0..y1 {
            for x in x0..x1 {
                let (dx, dy) = (x as f32 + 0.5 - ax, y as f32 + 0.5 - ay);
                let along = (dx * dir.0 + dy * dir.1).clamp(0.0, len);
                let (ox, oy) = (dx - dir.0 * along, dy - dir.1 * along);
                let half = 2.6 - 1.2 * along / len;
                let inside = (half - sqrt(ox * ox + oy * oy) + 0.5).clamp(0.0, 1.0);
                dot(cv, x, y, c, inside * a);
            }
        }
    }

    /// Sparks that rise off the flame
    fn sparks(&self, cv: &mut dyn Canvas, held: f32, fade: f32) {
        let hot = accent::tint(self.color, 0.4);
        for i in 0..9 {
            let life = self.t * (0.7 + 0.05 * i as f32) + i as f32 * 0.37;
            let life = life - (life as i32) as f32;
            let side = (i * 5 % 9) as f32 - 4.0;
            let x = self.center.x as f32 + side * 5.0 + 4.0 * wave(life * 1.5 + i as f32 * 0.3);
            let y = self.center.y as f32 - 28.0 - 66.0 * life;
            let a = (held * 2.0).min(1.0) * (1.0 - life) * fade;
            let (x, y) = (x as i16, y as i16);
            dot(cv, x, y, hot, a);
            dot(cv, x + 1, y, hot, a);
            dot(cv, x, y + 1, hot, a);
            dot(cv, x + 1, y + 1, hot, a * 0.6);
        }
    }
}

impl Shape<'_> for Ignite {
    fn bounds(&self) -> Rect {
        crate::ui::constant::screen()
    }

    fn draw(&mut self, cv: &mut dyn Canvas, _cache: &DrawingCache) {
        let held = ((self.t - START) / (HELD - START)).clamp(0.0, 1.0);
        let out = ((self.t - HELD) / (END - HELD)).clamp(0.0, 1.0);
        let fade = 1.0 - out;
        for (i, dir) in RAYS.into_iter().enumerate() {
            let on = (held * RAYS.len() as f32 - i as f32).clamp(0.0, 1.0);
            if on < 1.0 {
                self.ray(cv, dir, RAY_FROM, RAY_FROM + 9.0, UNLIT, 0.8 * fade);
            }
            if on > 0.0 {
                let c = accent::mix(WHITE, self.color, on);
                let from = RAY_FROM + 50.0 * out;
                self.ray(cv, dir, from, from + RAY_LEN * on + 60.0 * out, c, fade);
            }
        }
        self.flame(cv, held, fade);
        if held > 0.0 {
            self.sparks(cv, held, fade);
        }
    }

    fn cleanup(&mut self, _cache: &DrawingCache) {}
}

impl<'s> ShapeClone<'s> for Ignite {
    fn clone_at_bump<T>(self, bump: &'s T) -> Option<&'s mut dyn Shape<'s>>
    where
        T: LocalAllocLeakExt<'s>,
    {
        Some(bump.alloc_t()?.uninit.init(self))
    }
}
