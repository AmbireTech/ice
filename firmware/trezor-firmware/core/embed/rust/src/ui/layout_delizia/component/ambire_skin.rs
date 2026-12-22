//! Ambire boards, [ambire_branding]: the look Trezor's screens share with our
//! home screen ("Seven Night"): glass bars with a coloured edge round the page,
//! glass keys and rows, the accent where something is active.
//!
//! Trezor's components keep their layout and behaviour; they call in here for
//! what is behind their text. Everything is drawn with plain rectangles, a row
//! at a time, so a page costs little more than before.

use without_alloc::alloc::LocalAllocLeakExt;

use super::theme;
use crate::ui::constant::{HEIGHT, WIDTH};
use crate::ui::display::{accent, Color};
use crate::ui::geometry::{Offset, Point, Rect};
#[cfg(any(feature = "ambire_airgap", feature = "ambire_game"))]
use crate::ui::{geometry::Alignment2D, shape::ToifImage};
use crate::ui::shape::{Canvas, DrawingCache, Renderer, Shape, ShapeClone};

const INK: Color = Color::rgb(0x18, 0x1a, 0x1f);

/// Corner radius of keys and rows
const RADIUS: i16 = 6;

#[derive(Clone, Copy, PartialEq)]
enum Kind {
    /// The bar behind the title: its edge is at the bottom
    Title,
    /// The bar behind what a tap does: its edge is at the top
    Action,
    /// A key of this colour
    Key(Color),
    /// A row under the finger, lit from below
    Lit,
}

/// One piece of glass
struct Glass {
    area: Rect,
    kind: Kind,
    alpha: u8,
}

fn row(area: Rect, i: i16) -> Rect {
    Rect::from_top_left_and_size(area.top_left() + Offset::y(i), Offset::new(area.width(), 1))
}

/// a to b as i goes from 0 to n
fn ramp(a: i16, b: i16, i: i16, n: i16) -> u8 {
    (a as i32 + (b - a) as i32 * i as i32 / n.max(1) as i32) as u8
}

fn paint_bar(cv: &mut dyn Canvas, area: Rect, title: bool) {
    let h = area.height();
    let light = accent::now();
    for i in 0..h {
        let edge = if title { h - 1 - i } else { i };
        let r = row(area, i);
        if edge == 0 {
            cv.fill_rect(r, accent::color(light.second), 255);
            continue;
        }
        let mut c = INK;
        // light from the edge
        if edge < 14 {
            c = c.blend(accent::color(light.deep), ramp(60, 0, edge, 14));
        }
        // the gloss of the upper half
        if i * 20 < h * 9 {
            c = c.blend(Color::white(), ramp(66, 6, i * 20, h * 9));
        }
        if edge == 1 {
            c = c.blend(Color::white(), 60);
        }
        cv.fill_rect(r, c, 255);
        // the diagonal streaks of the home screen's bars
        let lean = i * 17 / h;
        for (a, b) in [(20, 42), (73, 83), (127, 166), (195, 207)] {
            let streak = Rect::new(Point::new(a - lean, r.y0), Point::new(b - lean, r.y1));
            cv.fill_rect(streak, Color::white(), 20);
        }
    }
}

impl Shape<'_> for Glass {
    fn bounds(&self) -> Rect {
        self.area
    }

    fn draw(&mut self, cv: &mut dyn Canvas, _cache: &DrawingCache) {
        let (area, alpha) = (self.area, self.alpha);
        let inner = area.shrink(1);
        match self.kind {
            Kind::Title | Kind::Action => paint_bar(cv, area, self.kind == Kind::Title),
            Kind::Key(c) => {
                // a dark key catches a little light, a lit one a lot
                let light = if c.luminance() > 80 { 110 } else { 18 };
                let top = c.blend(Color::white(), light);
                cv.fill_round_rect(area, RADIUS, c.blend(Color::white(), light + 28), alpha);
                cv.fill_round_rect(inner, RADIUS - 1, c, alpha);
                let half = Rect::new(inner.top_left(), Point::new(inner.x1, inner.center().y));
                cv.fill_round_rect(half, RADIUS - 1, top, alpha);
                let square = Rect::new(Point::new(half.x0, half.y1 - RADIUS), half.bottom_right());
                cv.fill_rect(square, top, alpha);
            }
            Kind::Lit => {
                cv.fill_round_rect(area, RADIUS, Color::rgb(0xc8, 0xcc, 0xd8), alpha);
                cv.fill_round_rect(inner, RADIUS - 1, INK, alpha);
                let h = inner.height();
                for i in 0..h {
                    // the corners' rows are shorter
                    let end = i.min(h - 1 - i);
                    let cut = [4, 2, 1, 1].get(end as usize).copied().unwrap_or(0);
                    let r = row(inner, i);
                    let r = Rect::new(r.top_left() + Offset::x(cut), r.bottom_right() - Offset::x(cut));
                    if i * 2 < h {
                        cv.fill_rect(r, Color::white(), ramp(110, 10, i * 2, h));
                    } else {
                        cv.fill_rect(r, accent::color(accent::now().main), ramp(0, 170, i * 2 - h, h));
                    }
                }
            }
        }
    }

    fn cleanup(&mut self, _cache: &DrawingCache) {}
}

impl<'s> ShapeClone<'s> for Glass {
    fn clone_at_bump<T>(self, bump: &'s T) -> Option<&'s mut dyn Shape<'s>>
    where
        T: LocalAllocLeakExt<'s>,
    {
        Some(bump.alloc_t()?.uninit.init(self))
    }
}

/// The title's bar, from the top of the screen down to `bottom`
pub fn title_bar<'s>(target: &mut impl Renderer<'s>, bottom: i16) {
    let area = Rect::new(Point::zero(), Point::new(WIDTH, bottom));
    target.render_shape(Glass { area, kind: Kind::Title, alpha: 255 });
}

/// The action's bar, from `top` down to the end of the screen
pub fn action_bar<'s>(target: &mut impl Renderer<'s>, top: i16) {
    let area = Rect::new(Point::new(0, top), Point::new(WIDTH, HEIGHT));
    target.render_shape(Glass { area, kind: Kind::Action, alpha: 255 });
}

/// The same bars for the home screen's pages, which paint straight on a canvas
#[cfg(feature = "ambire_joystick")]
pub fn paint_bars(cv: &mut dyn Canvas, title_bottom: i16, action_top: i16) {
    paint_bar(cv, Rect::new(Point::zero(), Point::new(WIDTH, title_bottom)), true);
    paint_bar(cv, Rect::new(Point::new(0, action_top), Point::new(WIDTH, HEIGHT)), false);
}

/// A key. One with the background's colour has no key, only its label; the
/// light grey of Trezor's pressed keys is the accent.
pub fn key<'s>(target: &mut impl Renderer<'s>, area: Rect, color: Color, alpha: u8) {
    if color != theme::BG {
        let color = if color == theme::GREY_LIGHT {
            accent::color(accent::now().main)
        } else {
            accent::paint(color)
        };
        target.render_shape(Glass { area, kind: Kind::Key(color), alpha });
    }
}

/// A row of a menu
pub fn menu_row<'s>(target: &mut impl Renderer<'s>, area: Rect, pressed: bool) {
    let kind = if pressed { Kind::Lit } else { Kind::Key(theme::GREY_EXTRA_DARK) };
    target.render_shape(Glass { area, kind, alpha: 255 });
}

/// The key with an x in the top left corner of a picture, in a square of
/// `size` that takes the tap
#[cfg(any(feature = "ambire_airgap", feature = "ambire_game"))]
pub fn exit_key<'s>(target: &mut impl Renderer<'s>, size: i16) {
    let area = Rect::from_size(Offset::uniform(size)).shrink(6);
    key(target, area, theme::GREY_EXTRA_DARK, 255);
    ToifImage::new(area.center(), theme::ICON_CLOSE.toif)
        .with_align(Alignment2D::CENTER)
        .with_fg(theme::GREY_EXTRA_LIGHT)
        .render(target);
}

/// Square root to about 0.1 %, plenty for a pixel's distance (core has none)
pub fn sqrt(v: f32) -> f32 {
    if v <= 0.0 {
        return 0.0;
    }
    let r = f32::from_bits((v.to_bits() >> 1) + 0x1fbb_4f2e);
    0.5 * (r + v / r)
}
