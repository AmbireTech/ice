# Runs inside the emulator (run.sh): opens each kind of screen with sample
# data, as the firmware's own code does, and saves its picture; then works the
# home screen with the joystick, the switch and taps, and checks where they lead.
import sys

import utime
import trezorui_api as ui
from trezor import TR
from trezor.enums import ButtonRequestType, RecoveryType
from trezor.ui import display

OUT = sys.argv[1].encode()
ADDR = "0x9f8F72aA9304c8B593d555F12eF6589cC3A579A2"
WORDS = "abandon ability able about above absent absorb abstract absurd abuse access accident".split()
STD, DANGER = ui.MenuItemIntent.STANDARD, ui.MenuItemIntent.DANGER

ui.disable_animation(True)
index = 0


def screen(name, make, *taps, hold=False):
    """Paints the screen, then again after each tap (x, y); with hold the
    last touch stays down"""
    global index
    index += 1
    display.record_start(OUT, index)
    try:
        ctx = make()
        layout = ctx.__enter__()
    except Exception as e:
        print("FAILED", index, name, repr(e))
        return
    print(index, name)
    timers = []

    def settle():
        layout.button_request()  # the firmware reads it after each event
        # what is due at once runs; longer timers (time-outs) do not
        for _ in range(8):
            due = [t for t, ms in timers if ms < 60]
            timers.clear()
            if not due:
                break
            for t in due:
                layout.timer(t)
        layout.request_complete_repaint()
        layout.paint()

    layout.attach_timer_fn(lambda token, ms: timers.append((token, ms)), None)
    settle()
    for i, (x, y) in enumerate(taps):
        layout.touch_event(1, x, y)
        layout.button_request()
        if not (hold and i == len(taps) - 1):
            layout.touch_event(4, x, y)
        settle()
    display.record_stop()
    ctx.__exit__(None, None, None)


class Bare:
    """A progress screen is a bare layout"""

    def __init__(self, layout, value):
        layout.progress_event(value, "")
        self.layout = layout

    def __enter__(self):
        return self.layout

    def __exit__(self, *_):
        pass


MENU = (218, 20)
NEXT = (120, 300)

pin = lambda: ui.request_pin(prompt="Enter PIN", attempts="", allow_cancel=True)
screen("pin", pin, (40, 130), (120, 130), (200, 190))
screen("pin wrong", lambda: ui.request_pin(prompt="Enter PIN", attempts="2 tries left", allow_cancel=False, wrong_pin=True))
screen("pin pressed", pin, (120, 190), hold=True)
screen("set pin", lambda: ui.flow_confirm_set_new_code(is_wipe_code=False), MENU)
screen("passphrase", lambda: ui.request_passphrase(prompt="Enter passphrase", prompt_empty="Continue with empty passphrase?", max_len=50), (120, 130), (40, 180))
screen("word count", lambda: ui.select_word_count(recovery_type=RecoveryType.NormalRecovery))
screen("bip39", lambda: ui.request_bip39(prompt="Word 3 of 12", prefill_word="", can_go_back=True), (40, 130))
screen("bip39 word", lambda: ui.request_bip39(prompt="Word 3 of 12", prefill_word="aban", can_go_back=True))
screen("reset", lambda: ui.confirm_reset_device(recovery=False), NEXT)
screen("reset menu", lambda: ui.confirm_reset_device(recovery=False), MENU)
screen("recovery", lambda: ui.confirm_reset_device(recovery=True))
screen("backup", lambda: ui.prompt_backup(), NEXT)
screen("backup menu", lambda: ui.prompt_backup(), MENU)
screen("share words", lambda: ui.show_share_words_extended(words=WORDS, subtitle=None, instructions=["Write down all 12 words in order.", "Never put your wallet backup anywhere digital."], instructions_verb=None, text_footer=None, text_confirm="I wrote down all 12 words in order.", text_check=""), NEXT, NEXT, NEXT)
screen("select word", lambda: ui.select_word(title="Select word 3 of 12", description="", words=WORDS[:3]))
screen("checklist", lambda: ui.show_checklist(title="Backup checklist", items=["Set number of shares", "Set threshold", "Write down and check all shares"], active=1, button="Continue"))
screen("number", lambda: ui.request_number(title="Number of shares", count=5, min_count=1, max_count=16, description="Each share is a list of 20 words.", more_info_callback=lambda n: "Each of the %d shares." % n))
screen("recovery home", lambda: ui.continue_recovery_homepage(text="Enter your backup.", subtext=None, button=None, recovery_type=RecoveryType.NormalRecovery, show_instructions=True, remaining_shares=None))
screen("tutorial", lambda: ui.tutorial(), NEXT, NEXT, NEXT)
address = lambda: ui.flow_get_address(address=ADDR, title="Receive", subtitle="Ethereum", description=None, hint=None, chunkify=True, address_qr=ADDR, case_sensitive=True, account="ETH #1", path="m/44'/60'/0'/0/0", xpubs=[], br_code=ButtonRequestType.Address, br_name="address")
screen("get address", address, NEXT)
screen("get address menu", address, MENU, (120, 90))
screen("send to", lambda: ui.confirm_value(title="Send", subtitle="Recipient", value=ADDR, description=None, chunkify=True, external_menu=True, verb=None))
screen("message", lambda: ui.confirm_value(title="Sign message", subtitle=None, value="Welcome to Ambire! Sign in to continue. This request will not trigger a transaction or cost any gas. Wallet address and nonce follow, so the text needs more than one page to show in full.", description="Message", is_data=False, page_counter=True, external_menu=True))
screen("data", lambda: ui.confirm_value(title="Input data", subtitle=None, value=bytes(range(120)), description="Size: 120 bytes", page_counter=True, external_menu=True), NEXT)
screen("trade", lambda: ui.confirm_trade(title="Swap", subtitle="Uniswap", sell_amount="- 120.5 USDC", buy_amount="+ 0.0312 ETH"))
summary = lambda: ui.confirm_summary(amount="0.25 ETH", amount_label="Amount", fee="0.000231 ETH", fee_label="Maximum fee", title="Send", account_items=[("Account", "ETH #1", False)], extra_items=[("Gas limit", "21000", False)], extra_title="Fee info", external_menu=False)
screen("summary", summary, NEXT)
screen("summary menu", summary, MENU)
screen("properties", lambda: ui.confirm_properties(title="Approve", subtitle="USDC", items=[("Spender", ADDR, True), ("Allowance", "Unlimited USDC", False)], external_menu=True))
screen("hold", lambda: ui.confirm_action(title="Sign transaction", action=None, description=None, hold=True, prompt_screen=True, prompt_title="Sign transaction"))
action = lambda: ui.confirm_action(title="Bluetooth", action=None, description="Bluetooth must be on to pair a new device. Turn it on?", verb="Turn on")
screen("action", action)
screen("action menu", action, MENU)
screen("prompt", lambda: ui.confirm_action(title="Change label", action=None, description="Change device name to Ambire Ice?", prompt_screen=True), NEXT)
screen("wipe", lambda: ui.confirm_action(title="Wipe device", action="All data will be erased.", description="Do you really want to wipe the device?", hold=True, hold_danger=True, prompt_screen=True))
screen("emphasized", lambda: ui.confirm_emphasized(title="Token approval", items=["Review details to ", (True, "approve"), " token spending."]))
screen("fido", lambda: ui.confirm_fido(title="FIDO2 register", app_name="github.com", icon_name="github", accounts=["ambire"]))
airgap = lambda: ui.select_menu(items=[("Scan request", STD), ("Connect to Ambire", STD), ("Camera test", STD)], current=0)
screen("menu", airgap)
screen("menu pressed", airgap, (120, 90), hold=True)
screen("menu cancel", lambda: ui.select_menu(items=[("Transaction info", STD), ("Account info", STD), ("Cancel sign", DANGER)], current=0))
screen("info", lambda: ui.show_info(title="Important", description="Never share your wallet backup with anyone.", button=("Continue", False)))
screen("error", lambda: ui.show_error(title="Bluetooth is off", description="Check that the airgap switch is not on AIR, then try again.", button="Close", allow_cancel=False))
screen("warning", lambda: ui.show_warning(title="Warning", button="Continue", value="", description="Unknown contract address.", allow_cancel=True, danger=False))
screen("danger", lambda: ui.show_danger(title="Unknown token", description="This token is not in the known list. Check its contract address.", value=ADDR), MENU)
screen("success", lambda: ui.show_success(title="Success", button="Continue", description="Transaction signed"))
screen("mismatch", lambda: ui.show_mismatch(title="Address mismatch?"))
# ---- account transactions (apps/ethereum/ambire_calls.py): the real pages of
# a made-up Safe batch, an owner change with a refund, a delegate call and an
# Ambire batch
def account_transactions():
    from apps.ethereum import ambire_calls
    from apps.ethereum.definitions import Definitions

    word = lambda v: v.to_bytes(32, "big") if isinstance(v, int) else bytes(32 - len(v)) + v
    me, bob, some = b"\x11" * 20, b"\x5a" * 20, b"\xc3" * 20
    usdc = bytes.fromhex("a0b86991c6218b36c1d19d4a2e9eb0ce3606eb48")
    aave = bytes.fromhex("87870bca3f3fd6335c3f4ce8392d69350b4fa4e2")
    none = bytes(20)
    approve = b"\x09\x5e\xa7\xb3" + word(aave) + b"\xff" * 32
    supply = b"\x61\x7b\xa0\x37" + word(usdc) + word(2500 * 10**6) + word(me) + word(0)
    send = b"\xa9\x05\x9c\xbb" + word(bob) + word(1500000)
    owner = b"\x0d\x58\x2f\x13" + word(bob) + word(2)
    batch = [(usdc, 0, approve, 0), (aave, 0, supply, 0), (bob, 10**17, b"", 0), (some, 0, b"\xde\xad\xbe\xef" + b"\x07" * 64, 0)]

    def pages(rows, tail=None):
        review = ambire_calls.Review(1, Definitions.from_encoded(None, None, 1), me=me, mine="This Safe")
        review.start("Safe transaction", review.network() + ", nonce 42", "Safe", me)
        try:
            coro = review.calls(rows, me, True)
            coro.send(None)
        except StopIteration:
            pass
        if tail:
            review.refund(tail, me)
        review.overview.extend((None, text, 5 if warning else 3) for text, warning, _ in review.steps)
        return review.pages

    everything = pages(batch) + pages([(me, 0, owner, 0)], [0, 0, b"", 0, 0, 60000, 10**9, none, none])[1:] + pages([(some, 0, send, 1)])[1:]
    for n, page in enumerate(everything):
        name = "account tx %d" % n
        if len(page) == 3:
            screen(name, lambda: ui.confirm_properties(title=page[0], subtitle=page[1], items=page[2], hold=False), (120, 300))
        elif isinstance(page[1], str):
            screen(name, lambda: ui.show_danger(title="Warning", description=page[0], value=page[1], verb_cancel="Cancel"))
        else:
            screen(name, lambda: ui.confirm_value_intro(title=page[0], value=page[1], subtitle=None, verb=None, verb_cancel=None, hold=False, chunkify=False))


account_transactions()

# (the brightness slider is left out: it needs an unlocked storage)
screen("thp code", lambda: ui.show_thp_pairing_code(title="One more step", description="Enter this code on your computer.", code="042 917"))
screen("firmware update", lambda: ui.confirm_firmware_update(description="Update to 2.9.1?", fingerprint="d1b959b2a4d5ae1cd83a42a83b2841ca0ff4c3e50972f5820792f700393e8e86"), MENU)
screen("progress", lambda: Bare(ui.show_progress(description="Signing transaction"), 620))
screen("progress title", lambda: Bare(ui.show_progress(description="Please wait", title="Starting Bluetooth", indeterminate=True), 300))

# ---- our own screens: the home screen, driven with the joystick and the switch
LEFT, UP, DOWN, RIGHT, CENTER = "A", "B", "D", "H", "P"
AIR, OFF_AIR = "1", "0"
# the simulated car (io/car/unix/car.c): its state, charge and name
FAR, FOUND, NEAR = "1255", "2255SL-296 GTB", "3087SL-296 GTB"


def put(path, value):
    with open(path, "w") as f:
        f.write(value)


def home(name, make, *steps, ends=False):
    """Paints the screen after each step: a key, a switch position, a tap,
    a number of ms to wait, a car, or what the car has to be told. With ends, the last step must leave the screen."""
    global index
    index += 1
    print(index, name)
    display.record_start(OUT, index)
    put("/tmp/ambire_joystick", "@")
    put("/tmp/ambire_airgap", OFF_AIR)
    put("/tmp/ambire_car", FAR)
    timers = []
    done = False
    with make() as layout:

        def run(ms):
            nonlocal done
            end = utime.ticks_add(utime.ticks_ms(), ms)
            while utime.ticks_diff(end, utime.ticks_ms()) > 0:
                due = timers[:]
                timers.clear()
                for t, _ in due:
                    done = done or layout.timer(t) is ui.LayoutState.DONE
                utime.sleep_ms(5)

        def paint():
            layout.request_complete_repaint()
            layout.paint()

        layout.attach_timer_fn(lambda token, ms: timers.append((token, ms)), None)
        run(40)
        paint()
        for step in steps:
            assert not done, "left the screen before " + repr(step)
            if isinstance(step, int):
                run(step)
            elif isinstance(step, tuple):
                layout.touch_event(1, *step)
                done = layout.touch_event(4, *step) is ui.LayoutState.DONE
            elif step[0] == "=":  # the car gets just these controls
                with open("/tmp/ambire_car_controls") as f:
                    got = f.read()
                assert got == step[1:], name + ": the car got " + got + ", not " + step[1:]
                continue
            elif len(step) >= 4:
                put("/tmp/ambire_car", step)
                run(40)
            elif step[0] == "+":  # a key held on
                put("/tmp/ambire_joystick", step[1:])
                run(40)
            elif step in (AIR, OFF_AIR):
                put("/tmp/ambire_airgap", step)
                run(40)
            else:
                put("/tmp/ambire_joystick", step)
                run(40)
                put("/tmp/ambire_joystick", "@")
                run(40)
            if not done:
                paint()
        assert done == ends, name + ": done is " + str(done)
    display.record_stop()


grid = lambda note=None, lockable=True: lambda: ui.show_homescreen(label="Ambire Ice", notification=note, lockable=lockable, skip_first_paint=False)
lock = lambda: ui.show_lockscreen(label="Ambire Ice", bootscreen=False, skip_first_paint=False)
home("bluetooth starts pairing", grid(), CENTER, ends=True)
home("connect page", grid(), LEFT, CENTER, CENTER)
home("air-gap page leaves when the switch moves", grid(), RIGHT, CENTER, AIR)
home("on AIR, the menu opens", grid(), AIR, RIGHT, CENTER, ends=True)
home("on AIR, bluetooth is off", grid(), AIR, CENTER, OFF_AIR)
home("switch page follows the switch", grid(), (200, 160), AIR, (120, 200))
home("settings", grid(), DOWN, CENTER, DOWN, UP, CENTER, ends=True)
home("no PIN, a warning", grid(("PIN NOT SET", 1, False), False), DOWN, CENTER, CENTER)
home("no backup, an alert", grid((TR.homescreen__title_seedless, 0, False)))
home("snake", grid(), (40, 160), RIGHT, CENTER, 700, CENTER, LEFT)
home("maze", grid(), (40, 160), CENTER, 200, CENTER)
home("snake comes out on the other side", grid(), (40, 160), RIGHT, CENTER, 4000)
for corner in ((86, 32), (153, 32), (86, 107), (153, 107)):
    home("a tile's corner", grid(), corner, ends=True)
# a tap between the tiles that opened a page would eat the press after it
home("between the tiles", grid(), (81, 60), (120, 113), CENTER, ends=True)
# the soft key and the name above it do what the soft key says, on each screen
BAR, NAME = (120, 306), (120, 240)
home("soft key starts pairing", grid(), BAR, ends=True)
home("the name starts pairing", grid(), NAME, ends=True)
home("soft key opens a page and closes it", grid(), LEFT, BAR, BAR, RIGHT, CENTER, ends=True)
home("soft key shows how to slide", grid(), AIR, BAR)
home("soft key on AIR opens the menu", grid(), AIR, RIGHT, BAR, ends=True)
home("soft key in the settings locks", grid(), DOWN, BAR, BAR, ends=True)
home("soft key: scramble, twice", grid(), DOWN, BAR, DOWN, BAR, BAR)
home("soft key: games, back", grid(), (40, 160), LEFT, DOWN, BAR)
home("soft key: snake pauses, plays, quits", grid(), (40, 160), RIGHT, BAR, 300, BAR, (60, 306), BAR, (180, 306))
home("soft key unlocks", lock, BAR, ends=True)
home("below the tiles, above the name", grid(), (120, 206), CENTER, ends=True)
home("scramble", grid(), DOWN, CENTER, DOWN, CENTER)
home("games, back", grid(), (40, 160), (160, 150))
CAR = ((40, 160), DOWN, CENTER)
# A B D H: left, forward, back, right (joystick.h); 01 02 04 08 forward, back,
# left, right, 10 lights, 20 turbo (car.h)
home("car: none yet, then found, then driving", grid(), *(CAR + ("=00", FOUND, NEAR, "=00")))
home("car: driving", grid(), *(CAR + (NEAR, "+B", "=01", "+J", "=09", "+A", "=04", "+D", "=02", "+@", "=00")))
home("car: a press stops it, the joystick chooses", grid(), *(CAR + (NEAR, CENTER, "+B", "=10", "+@", RIGHT, "=30", CENTER, "+B", "=31")))
home("car: left quits", grid(), *(CAR + (NEAR, CENTER, LEFT, "=stopped")))
home("car: by touch", grid(), *(CAR + (NEAR, (60, 250), 40, "=10", (180, 250), 40, "=30", (60, 250), 40, "=20", BAR, (180, 306), "=stopped")))
home("car: lost while stopped, found again", grid(), *(CAR + (NEAR, CENTER, FAR, NEAR, "+B", "=01")))
home("car: a press leaves the search", grid(), *(CAR + (CENTER, "=stopped")))
home("car: a held direction does not leave it", grid(), *(CAR + (NEAR, "+A", FAR, 500, "=04")))
home("car: on AIR", grid(), AIR, *(CAR + ("5255",)))
home("car: the radio starts", grid(), *(CAR + ("5255",)))
home("car: other states", grid(), *(CAR + ("4255QCAR-0000", "6255", "7255")))
home("car: nearly empty, a long name", grid(), *(CAR + ("3009SL-Daytona SP3 WWWWW",)))
home("locked, unlock", lock, CENTER, ends=True)
home("locked, games play", lock, LEFT, DOWN, CENTER)
screen("airgap QR", lambda: ui.ambire_show_ur(title="Scan with Ambire", ur_type="eth-signature", cbor=bytes(range(100))))
screen("airgap scan", lambda: ui.ambire_scan_ur())


# ---- press and hold: the pictures along the way, then the end
def hold(name, make, steps=(250, 501, 601, 550, 170), let_go=False):
    global index
    index += 1
    print(index, name)
    ui.disable_animation(False)
    display.record_start(OUT, index)
    timers = []
    done = False
    done_at = 0
    with make() as layout:
        layout.attach_timer_fn(lambda token, ms: timers.append((token, utime.ticks_add(utime.ticks_ms(), ms))), None)

        def run(ms):
            nonlocal done, done_at
            end = utime.ticks_add(utime.ticks_ms(), ms)
            while not done and utime.ticks_diff(end, utime.ticks_ms()) > 0:
                now = utime.ticks_ms()
                due = [t for t in timers if utime.ticks_diff(t[1], now) <= 0]
                for t in due:
                    timers.remove(t)
                    done = done or layout.timer(t[0]) is ui.LayoutState.DONE
                    done_at = utime.ticks_ms()
                utime.sleep_ms(10)

        # past the text page, and the slide to the next
        run(300)
        layout.touch_event(1, *NEXT)
        layout.touch_event(4, *NEXT)
        run(900)
        pressed_at = utime.ticks_ms()
        layout.touch_event(1, 120, 165)
        if let_go:
            run(1700)
            layout.touch_event(4, 120, 165)
            steps = (900,)
        for ms in steps + (600,):
            run(ms)
            if not done:
                layout.request_complete_repaint()
                layout.paint()
        if let_go:
            assert not done, name + ": confirmed though let go"
        else:
            assert done, name + ": held to the end, and not confirmed"
            # by the clock, not by the step: a slow machine paints for longer
            held = utime.ticks_diff(done_at, pressed_at)
            assert held >= 2200, name + ": confirmed after " + str(held) + " ms"
    display.record_stop()
    ui.disable_animation(True)


sign = lambda: ui.confirm_action(title="Sign transaction", action=None, description=None, hold=True, prompt_screen=True, prompt_title="Sign transaction")
wipe = lambda: ui.confirm_action(title="Wipe device", action="All data will be erased.", description="Do you really want to wipe the device?", hold=True, hold_danger=True, prompt_screen=True)
screen("hold, at rest", sign, NEXT)
screen("hold, at rest, danger", wipe, NEXT)
hold("holding", sign)
hold("holding, danger", wipe)
hold("let go too early", sign, let_go=True)

# ---- the accents: each on the picker, then on other screens. The storage is
# locked here, so nothing is saved, and the picker's choice stays until the
# next home screen
SETTINGS = (DOWN, CENTER)
PICKER = SETTINGS + (DOWN, DOWN, CENTER)
for name, way in (("purple", (RIGHT,)), ("blue", (RIGHT, RIGHT)), ("orange", (LEFT,)), ("pink", (DOWN,)), ("mint", (DOWN, RIGHT)), ("cyan", (DOWN, LEFT, LEFT)), ("ice", (DOWN, LEFT))):
    home("accent " + name, grid(), *(PICKER + way))
    screen(name + " pin", pin, (120, 190), hold=True)
    screen(name + " hold", sign, NEXT)
    screen(name + " menu", airgap, (120, 90), hold=True)
home("accent not saved: back to volt", grid(), *(PICKER + (LEFT, CENTER, CENTER, LEFT)))

# ---- with an unlocked storage the choice is kept
from trezor import config

config.init()
assert config.unlock("", None)
home("accent saved: mint", grid(), *(PICKER + (DOWN, RIGHT, CENTER, LEFT)))
home("mint again on a new home screen", grid(), RIGHT)
home("mint on the lock screen", lock, DOWN)
home("accent saved by touch: orange", grid(), DOWN, CENTER, (120, 142), (207, 72), (207, 72))
home("orange again", grid(), RIGHT)
home("scramble off", grid(), *(SETTINGS + (DOWN, CENTER)))
print("done")
