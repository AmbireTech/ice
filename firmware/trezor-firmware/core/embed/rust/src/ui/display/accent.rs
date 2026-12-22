//! Ambire boards, [ambire_branding]: the accent colours, a setting.
//!
//! The owner picks the main accent (what is active). The second one (edges,
//! the light behind the glass, the switch's knob) is worked out from it, so
//! that the two always stand apart: a light main accent gets a dark violet
//! partner, a dark one gets Volt, at least `HUES_APART` round the colour wheel,
//! and dimmed until its contrast to the main accent is `BETWEEN`. The palettes
//! are computed by the compiler, which refuses one that misses its contrasts.
//!
//! The theme's constants stay the default palette (Volt). `paint` swaps them
//! for the chosen one where the shapes take their colours.

use core::sync::atomic::{AtomicU8, Ordering};

use super::Color;

pub type Rgb = (u8, u8, u8);

/// WCAG contrast ratios: the main accent is also text on black
const MAIN_ON_BLACK: f32 = 5.3;
const TEXT_ON_BLACK: f32 = 8.5;
const SECOND_ON_BLACK: f32 = 2.9;
const BETWEEN: f32 = 3.0;
const HUES_APART: f32 = 75.0;

/// Hues of Ambire's Purple (as light) and Volt
const VIOLET_HUE: f32 = 272.6;
const VOLT_HUE: f32 = 69.4;

/// The light behind the glass has the accent's hue, never brighter than this
/// purple: text on it keeps its contrast in every accent
const GLOW: Rgb = (120, 40, 255);
const GLOW_BLUE: Rgb = (56, 113, 255);
/// Hues that turn olive when dark: they keep a violet light
const OLIVE: (f32, f32) = (45.0, 110.0);

pub struct Accent {
    pub name: &'static str,
    /// One of Ambire's own colours
    pub ambire: bool,
    pub main: Rgb,
    /// The main accent for text on the lit wallpaper
    pub text: Rgb,
    pub light: Rgb,
    pub mid: Rgb,
    pub dark: Rgb,
    pub second: Rgb,
    /// The second accent, as light on dark glass
    pub deep: Rgb,
    /// The two lights behind the glass
    pub glow: Rgb,
    pub glow2: Rgb,
}

/// The storage keeps the number in this list: only ever add at the end
pub const ACCENTS: [Accent; 8] = [
    accent("Volt", true, (0xd7, 0xff, 0x00)),
    accent("Purple", true, (0x60, 0x00, 0xff)),
    accent("Blue", true, (0x38, 0x71, 0xff)),
    accent("Orange", false, (0xff, 0x95, 0x00)),
    accent("Pink", false, (0xff, 0x8c, 0xd2)),
    accent("Mint", false, (0x3d, 0xf0, 0xa0)),
    accent("Cyan", false, (0x00, 0xe0, 0xff)),
    accent("Ice", false, (0xc4, 0xec, 0xff)),
];

/// The default, which the theme's constants are taken from
pub const VOLT: &Accent = &ACCENTS[0];

static CURRENT: AtomicU8 = AtomicU8::new(0);

pub fn index() -> usize {
    CURRENT.load(Ordering::Relaxed) as usize
}

/// Uses accent number `i` from the next paint on; the default if there is none
pub fn set(i: usize) {
    let i = if i < ACCENTS.len() { i } else { 0 };
    CURRENT.store(i as u8, Ordering::Relaxed);
}

pub fn now() -> &'static Accent {
    &ACCENTS[index()]
}

pub const fn color(c: Rgb) -> Color {
    Color::rgb(c.0, c.1, c.2)
}

/// The theme's accent colours in the chosen accent, any other colour as it is
pub fn paint(c: Color) -> Color {
    if index() == 0 {
        return c;
    }
    let a = now();
    for (from, to) in [
        (VOLT.main, a.main),
        (VOLT.light, a.light),
        (VOLT.mid, a.mid),
        (VOLT.dark, a.dark),
        (VOLT.second, a.second),
    ] {
        if c == color(from) {
            return color(to);
        }
    }
    c
}

/// `c` with a share `k` of white
pub const fn tint(c: Rgb, k: f32) -> Rgb {
    mix(c, (255, 255, 255), k)
}

/// `c` at a share `k` of its light
pub const fn shade(c: Rgb, k: f32) -> Rgb {
    mix((0, 0, 0), c, k)
}

pub const fn mix(a: Rgb, b: Rgb, k: f32) -> Rgb {
    const fn m(a: u8, b: u8, k: f32) -> u8 {
        (a as f32 + (b as f32 - a as f32) * k + 0.5) as u8
    }
    (m(a.0, b.0, k), m(a.1, b.1, k), m(a.2, b.2, k))
}

// ---------------------------------------------------------------- the rules

const fn accent(name: &'static str, ambire: bool, brand: Rgb) -> Accent {
    // light enough for text: Purple on black is not
    let (hue, mut l) = hue_lightness(brand);
    let mut main = brand;
    while contrast(main, (0, 0, 0)) < MAIN_ON_BLACK {
        l += 0.002;
        main = hsl(hue, l);
    }

    let mut text = main;
    while contrast(text, (0, 0, 0)) < TEXT_ON_BLACK {
        l += 0.002;
        text = hsl(hue, l);
    }

    let dark_partner = contrast(main, (0, 0, 0)) > 7.0;
    let wanted = if dark_partner { VIOLET_HUE } else { VOLT_HUE };
    let partner = apart(wanted, hue);
    let mut l = 0.5;
    while contrast(hsl(partner, l), (0, 0, 0)) < MAIN_ON_BLACK {
        l += 0.002;
    }
    while contrast(hsl(partner, l), main) < BETWEEN {
        l -= 0.002;
    }
    let second = hsl(partner, l);
    let deep = hsl(if dark_partner { partner - 10.0 } else { partner }, l * 0.76);

    assert!(contrast(main, (0, 0, 0)) >= MAIN_ON_BLACK, "too dark for text");
    assert!(contrast(second, (0, 0, 0)) >= SECOND_ON_BLACK, "too dark on black");
    assert!(contrast(second, main) >= BETWEEN, "the accents are too alike");

    let glow = if hue > OLIVE.0 && hue < OLIVE.1 {
        mix(deep, second, 0.3)
    } else {
        let mut l = 0.7;
        while luminance(hsl(hue, l)) > luminance(GLOW) {
            l -= 0.002;
        }
        hsl(hue, l)
    };
    // blue, or purple beside a blue
    let blue = hue_lightness(GLOW_BLUE).0;
    let glow2 = if max(hue - blue, blue - hue) < 30.0 { GLOW } else { GLOW_BLUE };

    Accent {
        name,
        ambire,
        main,
        text,
        light: shade(main, 0.83),
        mid: shade(main, 0.58),
        dark: shade(main, 0.16),
        second,
        deep,
        glow,
        glow2,
    }
}

/// `hue`, moved away from `from` when it is nearer than `HUES_APART`
const fn apart(hue: f32, from: f32) -> f32 {
    let mut d = hue - from;
    if d > 180.0 {
        d -= 360.0;
    } else if d < -180.0 {
        d += 360.0;
    }
    if d >= 0.0 && d < HUES_APART {
        from + HUES_APART
    } else if d < 0.0 && d > -HUES_APART {
        from - HUES_APART
    } else {
        hue
    }
}

const fn max(a: f32, b: f32) -> f32 {
    if a > b {
        a
    } else {
        b
    }
}

const fn min(a: f32, b: f32) -> f32 {
    -max(-a, -b)
}

/// WCAG relative luminance (the sRGB curve as a polynomial, within 0.002)
const fn luminance(c: Rgb) -> f32 {
    const fn linear(v: u8) -> f32 {
        let v = v as f32 / 255.0;
        v * (v * (v * 0.305_306 + 0.682_171_1) + 0.012_522_88)
    }
    0.2126 * linear(c.0) + 0.7152 * linear(c.1) + 0.0722 * linear(c.2)
}

const fn contrast(a: Rgb, b: Rgb) -> f32 {
    let (a, b) = (luminance(a) + 0.05, luminance(b) + 0.05);
    max(a, b) / min(a, b)
}

const fn hue_lightness(c: Rgb) -> (f32, f32) {
    let (r, g, b) = (c.0 as f32 / 255.0, c.1 as f32 / 255.0, c.2 as f32 / 255.0);
    let (hi, lo) = (max(r, max(g, b)), min(r, min(g, b)));
    let d = max(hi - lo, 0.001);
    let h = if hi == r {
        (g - b) / d
    } else if hi == g {
        (b - r) / d + 2.0
    } else {
        (r - g) / d + 4.0
    };
    (if h < 0.0 { h + 6.0 } else { h } * 60.0, (hi + lo) / 2.0)
}

/// Full saturation
const fn hsl(h: f32, l: f32) -> Rgb {
    const fn ch(n: f32, h: f32, l: f32) -> u8 {
        let k = (n + (h + 360.0) / 30.0) % 12.0;
        let v = l - min(l, 1.0 - l) * max(-1.0, min(min(k - 3.0, 9.0 - k), 1.0));
        (max(0.0, min(v, 1.0)) * 255.0 + 0.5) as u8
    }
    (ch(0.0, h, l), ch(8.0, h, l), ch(4.0, h, l))
}
