use xbuild::{CLibrary, Result, bail_unsupported};

// Ambire boards, [ambire_car]: the radio drives a Shell Bluetooth car
pub fn def_module(lib: &mut CLibrary) -> Result<()> {
    lib.add_include("car/inc");

    lib.add_define("USE_AMBIRE_CAR", Some("1"));

    if cfg!(feature = "emulator") {
        lib.add_source("car/unix/car.c");
    } else if cfg!(feature = "mcu_stm32u5") {
        lib.add_source("car/stm32u5/car.c");
    } else {
        bail_unsupported!();
    }

    Ok(())
}
