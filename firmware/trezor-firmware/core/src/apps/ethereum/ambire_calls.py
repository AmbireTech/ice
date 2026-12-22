# The calls inside an account's transaction, shown one by one: Safe
# transactions (EIP-712 SafeTx and execTransaction), Ambire account batches
# (EIP-712 and execute) and the nested calls of any other ERC-7730 format.
#
# Everything is a DisplayFormat (ambire_formats.py, Trezor's own, or a signed
# one from the host) run by Trezor's engine; this file adds what the engine
# lacks: nesting deeper than one level, the account that makes the calls, Safe's
# packed multiSend, and EIP-712 messages as a source of calls.
#
# Rules: decode everything before showing anything. What cannot be decoded is
# shown as an unknown call with all of its data, never left out. A delegate
# call is never decoded, except to Safe's own MultiSend contracts.
#
# The pages: an overview that lists the calls, one page for each, and a last one
# to hold. Technical values with no say in what happens are in the overview's
# menu. Names stand without their address only when the firmware itself knows
# the address, or the address was on the overview.

from micropython import const
from typing import TYPE_CHECKING

from trezor import log
from trezor.wire import DataError, ProcessError

from . import ambire_formats as formats
from .clear_signing import (
    SC_FUNC_SIG_BYTES,
    AddressNameFormatter,
    AmountFormatter,
    CalldataFormatter,
    ClearSigningFailed,
    ContainerPath,
    DisplayFormat,
    InvalidFormatDefinition,
    RawFormatter,
    TokenAmountFormatter,
    _word_bytes,
    find_display_format,
)
from .helpers import address_from_bytes, format_ethereum_amount, keccak256

if TYPE_CHECKING:
    from buffer_types import AnyBytes
    from typing import Any

    from trezor.messages import EthereumDefinitions
    from trezor.ui.layouts import StrPropertyType

    from .definitions import Definitions
    from .keychain import MsgInSignTx
    from .sign_typed_data import TypedDataEnvelope

    # callee, value (None: the calling contract decides it), data, operation
    Row = tuple[bytes, int | None, bytes, int]

_MAX_DEPTH = const(4)
# as for transactions (sign_tx._MAX_DATA_STORED); longer data is shown raw
_MAX_DATA = const(6144)
# In one transaction. ABI offsets can alias, so that little data makes many.
_MAX_CALLS = const(300)

# Gas a Safe's refund counts beside the call's own: a cold callee, value sent
# to a new account, the data
_CALL_OVERHEAD = const(50_000)

# What decoding hostile data can raise; not the wire's exceptions, such as a
# cancellation by the host
_UNDECODABLE = (ClearSigningFailed, DataError, ValueError, OverflowError, IndexError)

# What a row's value is, which sets its look (ui/layout/util.rs, ambire_look);
# None is plain monospace, for an address to check
_HEX = const(2)
_NAME = const(3)
_AMOUNT = const(4)
_WARN = const(5)

# Lines of the overview
_MAX_STEPS = const(8)

PRIMARY_TYPES = ("SafeTx", "AmbireOperation", "Ambire4337AccountOp")

_DELEGATE = "A delegate call runs this contract's code as your account. It can take everything in it."
_OWN_CALL = "This calls the account itself. It can change who controls it."

_MULTISEND = b"\x8d\x80\xff\x0a"
# Safe's MultiSend and MultiSendCallOnly deployments, the same on every chain
# https://github.com/safe-global/safe-deployments
_MULTISENDS = (
    b"\x96\x41\xd7\x64\xfc\x13\xc8\xb6\x24\xc0\x44\x30\xc7\x35\x6c\x1c\x7c\x81\x02\xe2"
    b"\x40\xa2\xac\xcb\xd9\x2b\xca\x93\x8b\x02\x01\x0e\x17\xa5\xb8\x92\x9b\x49\x13\x0d"
    b"\xa1\xda\xbe\xf3\x3b\x3b\x82\xc7\x81\x4b\x6d\x82\xa7\x9e\x50\xf4\xac\x44\x10\x2b"
    b"\xf2\x20\xd3\xb4\xdf\xb2\x3c\x4a\xde\x8c\x88\xe5\x26\xc1\x35\x3a\xba\xcb\xc3\x8f"
    b"\x04\x08\xef\x01\x19\x60\xd0\x23\x49\xd5\x02\x86\xd2\x05\x31\x22\x9b\xce\xf7\x73"
    b"\x8d\x29\xbe\x29\x92\x3b\x68\xab\xfd\xd2\x1e\x54\x1b\x93\x74\x73\x7b\x49\xcd\xad"
    b"\xa2\x38\xcb\xeb\x14\x2c\x10\xef\x7a\xd8\x44\x2c\x6d\x1f\x9e\x89\xe0\x7e\x77\x61"
    b"\x99\x87\x39\xbf\xda\xad\xde\x7c\x93\x3b\x94\x2a\x68\x05\x39\x33\x09\x8f\x9e\xda"
    b"\x0d\xfc\xcc\xb9\x52\x25\xff\xb0\x3c\x6f\xbb\x25\x59\xb5\x30\xc2\xb7\xc8\xa9\x12"
    b"\x38\x86\x9b\xf6\x6a\x61\xcf\x6b\xdb\x99\x6a\x6a\xe4\x0d\x58\x53\xfd\x43\xb5\x26"
    b"\x30\x9d\x0b\x19\x0f\xec\xca\x8e\x1d\x5d\x83\x09\xa1\x6f\x7e\x3c\xb1\x33\xe8\x85"
)
# Version 1.5.0, where a call to the zero address is a call to the Safe itself
_MULTISENDS_1_5 = (
    b"\xa8\x3c\x33\x6b\x20\x40\x1a\xf7\x73\xb6\x21\x9b\xa5\x02\x71\x74\x33\x8d\x18\x36"
    b"\x21\x85\x43\x28\x80\x04\xcd\x07\x83\x24\x72\xd4\x64\x64\x81\x73\xc7\x7d\x7e\xb7"
)


def _listed(address: bytes, addresses: bytes) -> bool:
    return any(address == addresses[i : i + 20] for i in range(0, len(addresses), 20))


def _multisend_calls(to: bytes, data: bytes, account: bytes) -> list[Row] | None:
    """The calls packed in Safe's multiSend(bytes), a delegate call to `to`:
    operation (1 byte), callee (20), value (32), data length (32), data"""
    self_calls = _listed(to, _MULTISENDS_1_5)
    if not self_calls and not _listed(to, _MULTISENDS):
        return None
    if data[:SC_FUNC_SIG_BYTES] != _MULTISEND:
        return None
    packed = formats.parse("b", data[SC_FUNC_SIG_BYTES:])[0]
    rows: list[Row] = []
    i = 0
    while i < len(packed):
        start = i + 85
        if start > len(packed):
            raise InvalidFormatDefinition
        end = start + int.from_bytes(packed[start - 32 : start], "big")
        if end > len(packed):
            raise InvalidFormatDefinition
        callee = packed[i + 1 : i + 21]
        if self_calls and callee == formats.ZERO:
            callee = account
        value = int.from_bytes(packed[i + 21 : i + 53], "big")
        rows.append((callee, value, packed[start:end], packed[i]))
        i = end
    return rows


class _Call:
    """What the engine reads of a transaction (MsgInSignTx), for a nested call"""

    definitions = None

    def __init__(self, chain_id: int, to: bytes, value: int | None, ask: bool) -> None:
        self.chain_id = chain_id
        self.to = to.hex()
        self.address_n: list[int] = []
        self.supports_definition_request = ask
        self._value = value

    @property
    def value(self) -> bytes:
        if self._value is None:
            raise InvalidFormatDefinition
        return self._value.to_bytes(32, "big")


def _short(address: str) -> str:
    """One line of an address: only for the user's own (the account, the key).
    An address to verify is always shown whole: a look-alike is cheap to make."""
    return f"{address[:8]}...{address[-6:]}"


def _walk(params: Any, path: Any, to: bytes) -> Any:
    """The value at a path of parameter indexes (and slices of bytes)"""
    if path == ContainerPath.To:
        return to
    if not isinstance(path, tuple) or not path:
        raise InvalidFormatDefinition
    for step in path:
        if isinstance(step, tuple):
            params = _word_bytes(params)
            if not isinstance(params, bytes):
                raise InvalidFormatDefinition
            params = params[step[0] :] if len(step) == 1 else params[step[0] : step[1]]
        elif isinstance(params, (list, tuple)):
            params = params[step]
        else:
            raise InvalidFormatDefinition
    return params


class Review:
    """The pages that show a transaction, collected before the first is shown"""

    def __init__(
        self,
        chain_id: int,
        defs: Definitions,
        ask: bool = False,
        me: bytes | None = None,
        mine: str = "This account",
    ) -> None:
        # the account that signs: the sender, or the one the message is bound to
        self.me = me
        self.mine = mine  # what the pages call it
        self.n_calls = 0
        self.chain_id = chain_id
        self.defs = defs
        self.ask = ask  # the host can be asked for signed definitions
        # (title, subtitle, rows), (text, value) for warnings, (title, data)
        self.pages: list[tuple] = []
        # one line for each call: (text, is a warning, the number on its page)
        self.steps: list[tuple[str, bool, str]] = []
        self.number = ""  # of the call being decoded
        self.overview: list[StrPropertyType] | None = None  # rows of the first page
        self.shown: bytes | None = None  # the account there, with its address
        self.addresses: list[StrPropertyType] = []  # in full, behind its menu
        self.details: list[StrPropertyType] = []  # behind its menu
        self.fee: list[StrPropertyType] = []  # for the last page
        self.blind = False  # something could not be decoded

    # --- Rows

    def who(
        self, label: str, address: bytes, account: bytes | None = None
    ) -> list[StrPropertyType]:
        """An address: its name, when the firmware knows it, or itself"""
        from .sc_constants import lookup_known_address

        name = (
            self.mine
            if address == self.me
            else formats.name_of(self.chain_id, address)
            or lookup_known_address(self.chain_id, address)
        )
        if name:
            return [(label, name, _NAME)]
        text = address_from_bytes(address, self.defs.network)
        if address == account:
            rows: list[StrPropertyType] = [(label, "The same account", _NAME)]
            if address != self.shown:
                rows.append((None, text, _HEX))
            return rows
        return [(label, text, _HEX)]

    def native(self, amount: int) -> str:
        return format_ethereum_amount(amount, None, self.defs.network)

    def network(self) -> str:
        from .networks import UNKNOWN_NETWORK

        if self.defs.network is UNKNOWN_NETWORK:
            return f"Chain ID {self.chain_id}"
        return self.defs.network.name

    def props(
        self, title: str, where: str | None, rows: list[StrPropertyType]
    ) -> None:
        self.pages.append((title, where, rows))

    def step(self, text: str, warning: bool = False) -> None:
        self.steps.append((text, warning, self.number))

    def mark_warning(self) -> None:
        text, _, number = self.steps[-1]
        self.steps[-1] = (text, True, number)

    def warn(self, text: str, value: str = "") -> None:
        self.pages.append((text, value))

    # --- Calls

    async def calls(
        self,
        rows: list[Row],
        account: bytes | None,
        safe: bool = False,
        at: str = "",
        depth: int = 0,
    ) -> None:
        """Pages for each call `account` makes (None: an account unknown to us)"""
        n = len(rows)
        self.n_calls += n
        if self.n_calls > _MAX_CALLS:
            raise InvalidFormatDefinition
        if n == 0:
            self.step("No action")
            self.props("No action", None, [("Effect", "Makes no calls", _NAME)])
        for i, row in enumerate(rows):
            number = f"{at}{i + 1}"
            where = f"{number} of {at}{n}" if at or n > 1 else None
            mark = len(self.pages), len(self.steps)
            self.number = number if where else ""
            try:
                known = await self.call(
                    row, account, safe, where, number + "." if where else "", depth
                )
            except _UNDECODABLE as e:
                if __debug__:
                    log.warning(__name__, "undecodable call: %s", type(e).__name__)
                known = False
            if not known:
                # drop the pages of the part that did decode
                self.pages = self.pages[: mark[0]]
                self.steps = self.steps[: mark[1]]
                self.number = number if where else ""
                self.unknown(row, account, where)

    def unknown(self, row: Row, account: bytes | None, where: str | None) -> None:
        to, value, data, operation = row
        title = "Unknown call"
        self.blind = True
        rows = self.who("Contract", to, account)
        if operation:
            title = "Delegate call"
            self.warn(_DELEGATE, address_from_bytes(to, self.defs.network))
            if operation != 1:
                rows.append(("Operation", str(operation), _NAME))
        elif to == account:
            self.warn(_OWN_CALL)
        if value:
            rows.insert(0, ("Value sent", self.native(value), _AMOUNT))
        rows.append(("The device can't read it", "Check it in the app", _WARN))
        self.step(title, True)
        self.props(title, where, rows)
        if data:
            self.pages.append(("Call data", data))

    async def call(
        self,
        row: Row,
        account: bytes | None,
        safe: bool,
        where: str | None,
        at: str,
        depth: int,
    ) -> bool:
        """Adds the pages of one call. False: the call is unknown."""
        to, value, data, operation = row
        if depth >= _MAX_DEPTH or len(data) > _MAX_DATA:
            return False

        if operation:
            if operation != 1 or value != 0 or account is None:
                return False
            legs = _multisend_calls(to, data, account)
            if legs is None:
                return False
            await self.calls(legs, account, safe, at, depth + 1)
            return True

        if not data:
            if value is None:
                return False
            if value == 0 and to in (account, formats.ZERO):
                effect = "Does nothing but use up its nonce"
                self.step("No action")
                self.props("No action", where, [("Effect", effect, _NAME)])
            else:
                amount = self.native(value)
                self.step("Send " + amount)
                rows: list[StrPropertyType] = [("Amount", amount, _AMOUNT)]
                self.props("Send", where, rows + self.who("To", to, account))
            return True

        if to == formats.FEE_COLLECTOR and value == 0:
            return self.gas_tank_fee(data, where)

        if len(data) < SC_FUNC_SIG_BYTES:
            return False
        func_sig = data[:SC_FUNC_SIG_BYTES]

        if to == account:
            found = formats.lookup(
                formats.SAFE_SELF if safe else formats.AMBIRE_SELF, func_sig
            )
            if found is not None:
                if found[1] is not None:
                    self.warn(found[1])
                await self.format(found[0], row, account, where, at, depth)
                if found[1] is not None:
                    self.mark_warning()
                return True

        # Safe's and Ambire's accounts are proxies, each at its own address
        found = formats.lookup(formats.ENTRY_POINTS, func_sig)
        if found is not None:
            display_format = found[0]
            if found[1] is not None:
                self.warn(found[1])
        else:
            tx: Any = _Call(self.chain_id, to, value, self.ask)
            display_format = await find_display_format(func_sig, to, tx, nested=True)
        if display_format is None:
            return False
        await self.format(display_format, row, account, where, at, depth)
        if found is not None and found[1] is not None:
            self.mark_warning()
            self.blind = True  # only a hash is approved
        return True

    def gas_tank_fee(self, data: bytes, where: str | None) -> bool:
        """Ambire's note to its relayer to take the fee from the gas tank"""
        what, amount, symbol = formats.parse("sus", data)
        if what != "gasTank" or not 0 < len(symbol) <= 12:
            return False
        if not all(c.isalpha() or c.isdigit() or c == "." for c in symbol):
            return False
        amounts = formats.gas_tank_amount(amount, symbol)
        self.step("Pay fee " + amounts)
        self.props(
            "Pay fee",
            where,
            [("Fee", amounts, _AMOUNT), ("From", "Ambire gas tank", _NAME)],
        )
        return True

    async def format(
        self,
        f: DisplayFormat,
        row: Row,
        account: bytes | None,
        where: str | None,
        at: str,
        depth: int,
        tx: MsgInSignTx | None = None,
    ) -> None:
        """Adds the pages of a call that has a display format, then those of
        the calls nested in it. `tx`: the transaction, if the call is its own."""
        from trezor.ui.layouts.properties import AboveThreshold

        from .tokens import UNKNOWN_TOKEN

        to, value, data, _ = row
        plain = []
        nested = []
        value_shown = False
        for d in f.field_definitions:
            if isinstance(d.formatter, (formats.Calls, CalldataFormatter)):
                nested.append(d)
            else:
                plain.append(d)
                if d.path == ContainerPath.Value and d.formatter is AmountFormatter:
                    value_shown = True

        params, fields = await DisplayFormat(
            None, f.func_sig, f.intent, f.parameter_definitions, plain
        ).parse_calldata(
            memoryview(data)[SC_FUNC_SIG_BYTES:],
            tx or _Call(self.chain_id, to, value, self.ask),  # type: ignore [Argument type]
            self.defs,
        )

        if f.binding_context is None and not nested and to == account:
            raise InvalidFormatDefinition  # an account is no token
        # amounts first: they are what the page is about
        amounts: list[StrPropertyType] = []
        rows: list[StrPropertyType] = []
        step = f.intent
        for d, ((label, text, _), token, token_address) in zip(plain, fields):
            look = _NAME
            if isinstance(text, AboveThreshold):
                # "All" of a balance is an amount; anything else is no limit
                text = text.message
                look = _AMOUNT if text == "All" else _WARN
                # (the lines of a list have their symbols)
                if token not in (None, UNKNOWN_TOKEN) and "\n" not in text:
                    text = f"{text} {token.symbol}"
            elif d.formatter is AmountFormatter or isinstance(
                d.formatter, (TokenAmountFormatter, formats.Steps)
            ):
                look = _AMOUNT
            if text is None:
                raise InvalidFormatDefinition
            if d.formatter is AddressNameFormatter:
                if d.path != ContainerPath.From and not isinstance(d.path, str):
                    whom = _walk(params, d.path, to)
                    if isinstance(whom, bytes) and len(whom) == 20:
                        rows.extend(self.who(label, whom, account))
                        continue
                    look = _HEX  # not an address: no name of ours either
            elif look == _NAME and (
                # text from the call itself must not pass for a name of ours
                (d.formatter is RawFormatter and not text.isdigit())
                or (len(text) > 24 and " " not in text)
            ):
                look = _HEX
            if look in (_NAME, _HEX):
                rows.append((label, text, look))
                continue
            # the step tells every amount but what comes back, each once
            line = text.replace("\n", " + ")
            if not amounts:
                step = f"{step} {line}"
            elif "eceive" not in label and all(row[1] != text for row in amounts):
                step = f"{step} + {line}"
            amounts.append((label, text, look))
            if token is UNKNOWN_TOKEN:
                assert token_address is not None
                contract = address_from_bytes(token_address, self.defs.network)
                amounts.append(("Unknown token", contract, _HEX))
        if value and not value_shown:
            text = self.native(value)
            step = f"{step} + {text}" if amounts else f"{step} {text}"
            amounts.append(("Value sent", text, _AMOUNT))
        rows = amounts + rows
        batch = any(isinstance(d.formatter, formats.Calls) for d in nested)
        if batch and to != self.me:
            # any contract can have a function of this name
            contract = address_from_bytes(to, self.defs.network)
            rows.append(("Account (check it's yours)", contract, None))
            if depth == 0:
                self.shown = to
        elif batch:
            rows.extend(self.who("Account", to))
        elif f.provider_name:
            rows.append(("App", f.provider_name, _NAME))
        elif (f.binding_context is not None or nested) and (to != self.me or not rows):
            rows.extend(self.who("Contract", to, account))
        if nested and self.overview is None and not self.pages:
            self.overview = rows
            where = self.network()
        if amounts or not nested:  # what it moves itself is an action too
            self.step(step, any(row[2] == _WARN for row in rows))
        self.props(f.intent, where, rows)

        for d in nested:
            formatter = d.formatter
            if isinstance(formatter, formats.Calls):
                safe = f.func_sig == formats.SAFE_EXEC
                await self.calls(formatter.resolve(params), to, safe, at, depth + 1)
                if safe:
                    self.refund(params, to, where)
                continue
            assert isinstance(formatter, CalldataFormatter)
            blobs = _walk(params, d.path, to)
            callees = _walk(params, formatter.callee_path, to)
            if not isinstance(blobs, list):
                blobs = [blobs]
                callees = [callees]
            elif not isinstance(callees, list):
                callees = [callees] * len(blobs)
            if len(callees) != len(blobs):
                raise InvalidFormatDefinition
            calls: list[Row] = []
            for callee, blob in zip(callees, blobs):
                if not isinstance(blob, bytes) or not isinstance(callee, bytes):
                    raise InvalidFormatDefinition
                if len(callee) != 20:
                    raise InvalidFormatDefinition
                calls.append((callee, None, (formatter.selector or b"") + blob, 0))
            await self.calls(calls, None, False, at, depth + 1)

    def refund(self, p: list[Any], safe: bytes, where: str | None = None) -> None:
        """The gas a Safe pays back to whoever sends its transaction:
        (gas used + base gas) * gas price, without a limit for tokens"""
        from .tokens import UNKNOWN_TOKEN

        safe_gas, base_gas, gas_price, gas_token, receiver = p[4:9]
        if not gas_price:
            return  # then the Safe pays nothing, whatever the rest says
        self.warn("The Safe also pays a gas refund for this transaction.")
        token = None if gas_token == formats.ZERO else self.defs.get_token(gas_token)
        # with a gas price, the call itself gets safeTxGas and no more
        # (and data costs gas to copy, more the longer it is)
        most = (safe_gas + base_gas + _CALL_OVERHEAD + 16 * len(p[2])) * gas_price
        amount = format_ethereum_amount(most, token, self.defs.network)
        rows: list[StrPropertyType] = [("Refund, up to about", amount, _AMOUNT)]
        if token is UNKNOWN_TOKEN:
            rows.append(
                ("Unknown token", address_from_bytes(gas_token, self.defs.network), _HEX)
            )
        if receiver == formats.ZERO:
            rows.append(("Paid to", "Whoever sends it", _NAME))
        else:
            rows.extend(self.who("Paid to", receiver))
        rows.extend(self.who("Paid by", safe))
        self.fee.append(("Gas refund, up to", amount, _AMOUNT))
        self.props("Gas refund", where, rows)

    # --- Showing

    def start(
        self, title: str, where: str, label: str, account: bytes
    ) -> None:
        """The overview of an account's message, with the account in full"""
        contract = address_from_bytes(account, self.defs.network)
        self.addresses.append((label, contract, None))
        self.overview = [(label, _short(contract), _HEX)]
        self.props(title, where, self.overview)

    async def show(self) -> None:
        from trezor.ui.layouts import confirm_blob, confirm_properties, show_danger

        steps = self.steps
        if self.overview is not None and steps:
            n = len(steps)
            rows = self.overview
            label = f"{n} actions" if n > 1 else "Action"
            room = _MAX_STEPS
            # when they don't all fit, the ones with a warning go first
            for text, warning, number in (
                steps
                if n <= room
                else [s for s in steps if s[1]] + [s for s in steps if not s[1]]
            )[:room]:
                if number:
                    text = f"{number}. {text}"
                rows.append((label, text, _WARN if warning else _NAME))
                label = None
            if n > _MAX_STEPS:
                rows.append((None, f"and {n - _MAX_STEPS} more", _WARN))
        for page in self.pages:
            if len(page) == 3:
                title, where, rows = page
                if rows is self.overview and self.details:
                    await _confirm_overview(
                        title, where, rows, self.addresses, self.details
                    )
                else:
                    await confirm_properties("ambire_call", title, rows, where)
            elif isinstance(page[1], str):
                await show_danger("ambire_warning", page[0], page[1])
            else:
                await confirm_blob(
                    "ambire_data", page[0], page[1], ask_pagination=True
                )


async def _confirm_overview(
    title: str,
    where: str | None,
    rows: list[StrPropertyType],
    addresses: list[StrPropertyType],
    details: list[StrPropertyType],
) -> None:
    import trezorui_api
    from trezor import TR
    from trezor.ui.layouts import create_info_menu_leaf
    from trezor.ui.layouts.menu import Menu, cancel_leaf, confirm_with_menu

    menu = Menu(
        [
            create_info_menu_leaf("Full addresses", addresses),
            create_info_menu_leaf("Details", details),
            cancel_leaf(TR.buttons__cancel),
        ]
    )
    with trezorui_api.confirm_properties(
        title=title, subtitle=where, items=rows, external_menu=True
    ) as layout:
        await confirm_with_menu(layout, menu, "ambire_call")


async def try_confirm(
    data: AnyBytes,
    to: bytes,
    sender: bytes,
    msg: MsgInSignTx,
    defs: Definitions,
    maximum_fee: str,
) -> bool:
    """Confirms a transaction to a Safe's or an Ambire account's entry point"""
    if not to or len(data) < SC_FUNC_SIG_BYTES:
        return False
    found = formats.lookup(formats.ENTRY_POINTS, bytes(data[:SC_FUNC_SIG_BYTES]))
    if found is None:
        return False
    try:
        await _confirm(data, found[0], to, sender, msg, defs, maximum_fee, found[1])
    except _UndecodableTx:
        return False
    return True


async def confirm_nested(
    data: AnyBytes,
    display_format: DisplayFormat,
    to: bytes,
    sender: bytes | None,
    msg: MsgInSignTx,
    defs: Definitions,
    maximum_fee: str,
) -> None:
    """Confirms a transaction that has a format (Trezor's or the host's)"""
    await _confirm(data, display_format, to, sender, msg, defs, maximum_fee)


class _UndecodableTx(ClearSigningFailed):
    pass


async def _confirm(
    data: AnyBytes,
    display_format: DisplayFormat,
    to: bytes,
    sender: bytes | None,
    msg: MsgInSignTx,
    defs: Definitions,
    maximum_fee: str,
    warning: str | None = None,
) -> None:
    import trezorui_api
    from trezor import TR
    from trezor.ui.layouts.common import raise_if_not_confirmed

    from .helpers import get_account_and_path

    value = int.from_bytes(msg.value, "big")
    review = Review(msg.chain_id, defs, bool(msg.supports_definition_request), sender, "Your account")
    if warning is not None:
        review.warn(warning)
    try:
        await review.format(
            display_format, (to, value, bytes(data), 0), sender, None, "", 0, msg
        )
    except _UNDECODABLE as e:
        if __debug__:
            log.warning(__name__, "undecodable transaction: %s", type(e).__name__)
        raise _UndecodableTx
    await review.show()

    account, account_path = get_account_and_path(msg.address_n)
    account_items: list[StrPropertyType] = []
    if account_path:
        account_items = [
            (TR.words__account, account, None),
            (TR.address_details__derivation_path, account_path, None),
        ]
    with trezorui_api.confirm_summary(
        amount=review.native(value) if value else None,
        amount_label=TR.words__amount if value else None,
        fee=maximum_fee,
        fee_label=TR.send__maximum_fee,
        title=TR.words__title_summary,
        account_items=account_items or None,
        account_title=TR.address_details__account_info,
        extra_items=[
            (TR.words__address, address_from_bytes(to, defs.network), None),
            ("Network", review.network(), None),
        ],
        extra_title=TR.ethereum__contract_address,
    ) as layout:
        await raise_if_not_confirmed(layout, "ambire_call/summary")


# --- EIP-712 --------------------------------------------------------------------------

# Type hashes, as in the contracts:
# EIP712Domain(uint256 chainId,address verifyingContract)
_SAFE_DOMAIN = b"\x47\xe7\x95\x34\xa2\x45\x95\x2e\x8b\x16\x89\x3a\x33\x6b\x85\xa3\xd9\xea\x9f\xa8\xc5\x73\xf3\xd8\x03\xaf\xb9\x2a\x79\x46\x92\x18"
# EIP712Domain(string name,string version,uint256 chainId,address verifyingContract,bytes32 salt)
_AMBIRE_DOMAIN = b"\xd8\x7c\xd6\xef\x79\xd4\xe2\xb9\x5e\x15\xce\x8a\xbf\x73\x2d\xb5\x1e\xc7\x71\xf1\xca\x2e\xdc\xcf\x22\xa4\x6c\x72\x9a\xc5\x64\x72"
# SafeTx(address to,uint256 value,bytes data,uint8 operation,uint256 safeTxGas,uint256 baseGas,uint256 gasPrice,address gasToken,address refundReceiver,uint256 nonce)
_SAFE_TX = b"\xbb\x83\x10\xd4\x86\x36\x8d\xb6\xbd\x6f\x84\x94\x02\xfd\xd7\x3a\xd5\x3d\x31\x6b\x5a\x4b\x26\x44\xad\x6e\xfe\x0f\x94\x12\x86\xd8"
# AmbireOperation(address account,bytes32 hash)
_OPERATION = b"\xa7\xdb\xc2\xad\xa4\x55\x96\x26\xcc\x13\xa4\x8c\x54\x6d\x8a\x56\xe8\xfe\xe6\x9d\xdb\x1c\xe7\xf3\x40\x2c\x00\x11\xac\x28\x99\x13"
# Ambire4337AccountOp(address account,uint256 chainId,uint256 nonce,bytes initCode,bytes32 accountGasLimits,uint256 preVerificationGas,bytes32 gasFees,bytes paymasterAndData,bytes callData,Transaction[] calls,bytes32 hash)Transaction(address to,uint256 value,bytes data)
_USER_OP = b"\x5d\xda\x18\xc4\x6b\xff\xc3\x21\xb3\x95\xec\x8d\x78\xce\x4a\x34\xe5\xbe\xe9\xc3\x43\xce\xcd\x30\x9c\x9c\xca\x06\x0f\x97\xf5\xb5"


async def _struct(
    envelope: TypedDataEnvelope, name: str, path: list[int]
) -> tuple[list[Any], bytes]:
    """The values of a struct, each fetched once, and the struct's hash over
    those same values"""
    from trezor.enums import EthereumDataType as T

    from .sign_typed_data import _get_array_size, encode_field, get_value

    w = keccak256()
    envelope.hash_type(w, name)
    values: list[Any] = []
    for i, member in enumerate(envelope.types[name].members):
        at = path + [i]
        t = member.type
        if t.data_type == T.ARRAY:  # Transaction[], the types have no other
            assert t.entry_type is not None and t.entry_type.struct_name is not None
            array = keccak256()
            structs = []
            n = await _get_array_size(at)
            if n > _MAX_CALLS:
                raise ProcessError("Too many calls")
            for j in range(n):
                v, h = await _struct(envelope, t.entry_type.struct_name, at + [j])
                structs.append(v)
                array.extend(h)
            values.append(structs)
            w.extend(array.get_digest())
            continue
        value = bytes(await get_value(t, at))
        encode_field(w, t, value)
        values.append(int.from_bytes(value, "big") if t.data_type == T.UINT else value)
    return values, w.get_digest()


class TypedDataReview:
    """A decoded message: its pages and the hashes of what they show"""

    def __init__(self, review: Review, domain_hash: bytes, message_hash: bytes) -> None:
        self.review = review
        self.domain_hash = domain_hash
        self.message_hash = message_hash

    async def confirm(
        self, show_message_hash: AnyBytes | None, signer: bytes | None = None
    ) -> bytes:
        """Shows the message and returns the digest to sign"""
        from trezor.ui.layouts import confirm_properties, confirm_value

        h = keccak256(b"\x19\x01")
        h.extend(self.domain_hash)
        h.extend(self.message_hash)
        digest = h.get_digest()
        shown = "0x" + digest.hex()

        if show_message_hash is not None and self.message_hash != show_message_hash:
            raise DataError("Message hash mismatch")
        review = self.review
        review.details.append(("Transaction hash", shown, None))
        if show_message_hash is not None and len(review.details) < 4:
            # (the page takes four; this one was compared above)
            review.details.append(("Message hash", "0x" + self.message_hash.hex(), None))
        if signer is not None:
            key = address_from_bytes(signer, review.defs.network)
            review.addresses.append(("Signing key", key, None))
        await review.show()
        if review.blind:
            # the one way left to know what is signed
            await confirm_value(
                "Transaction hash", shown, "Compare it with the app's", "ambire_hash"
            )
        n = len(review.steps)
        rows: list[StrPropertyType] = [
            ("You approve", f"{n} actions" if n > 1 else review.steps[0][0], _WARN if any(s[1] for s in review.steps) else _NAME),
        ]
        rows.extend(review.fee)
        if signer is not None:
            rows.append(("Signing key", _short(key), _HEX))
        await confirm_properties(
            "ambire_sign", "Sign", rows, review.network(), hold=True
        )
        return digest


async def typed_data(
    envelope: TypedDataEnvelope, definitions: EthereumDefinitions | None
) -> TypedDataReview | None:
    """Decodes an account's transaction. None: the message is something else,
    and is shown field by field."""
    primary = envelope.primary_type
    if primary not in PRIMARY_TYPES:
        return None
    # The types must be the contracts' own, to the letter. Names of letters
    # only: one with a comma could spell several members.
    for struct in envelope.types.values():
        if not all(m.name.isalpha() for m in struct.members):
            return None
    domain_type = keccak256(envelope.encode_type("EIP712Domain")).get_digest()
    message_type = keccak256(envelope.encode_type(primary)).get_digest()
    safe = primary == "SafeTx"
    if domain_type != (_SAFE_DOMAIN if safe else _AMBIRE_DOMAIN):
        return None
    if message_type not in (_SAFE_TX, _OPERATION, _USER_OP):
        return None
    # Only arrays of structs hash differently without it. The host must not get
    # the same signature with this review off.
    if message_type == _USER_OP and not envelope.metamask_v4_compat:
        return None

    domain, domain_hash = await _struct(envelope, "EIP712Domain", [0])
    m, message_hash = await _struct(envelope, primary, [1])
    chain_id, account = domain[-2:] if safe else domain[2:4]
    # A host that answers definition requests says so with an empty display
    # format: the message has no field for it, and typed data no format
    ask = definitions is not None and definitions.encoded_display_format == b""
    review = Review(
        chain_id,
        _definitions(definitions, chain_id),
        ask,
        account,
        "This Safe" if safe else "This account",
    )
    try:
        if safe:
            await _safe_tx(review, account, m)
        else:
            if domain[0] != b"Ambire" or domain[1] != b"1" or any(domain[4]):
                raise InvalidFormatDefinition
            if m[0] != account:
                raise InvalidFormatDefinition
            await _ambire_op(review, account, m, message_type)
    except _UNDECODABLE as e:
        if __debug__:
            log.warning(__name__, "undecodable typed data: %s", type(e).__name__)
        # The type is the account's own, but it would refuse this message, or
        # it has more calls than can be reviewed: not for the raw display,
        # which has no warnings and can be skipped
        raise ProcessError("Invalid account transaction")
    return TypedDataReview(review, domain_hash, message_hash)


def _definitions(encoded: EthereumDefinitions | None, chain_id: int) -> Definitions:
    """The definitions for the chain in the message's domain"""
    from .definitions import Definitions

    if encoded is not None:
        try:
            return Definitions.from_encoded(
                encoded.encoded_network, encoded.encoded_token, chain_id
            )
        except DataError as e:
            # sent for another network, which the raw display does not mind
            if __debug__:
                log.warning(__name__, "definitions not for this chain: %s", e.message)
    return Definitions.from_encoded(None, None, chain_id)


async def _safe_tx(review: Review, safe: bytes, m: list[Any]) -> None:
    to, value, data, operation = m[:4]
    if operation > 1:
        raise InvalidFormatDefinition  # the Safe refuses it
    review.start("Safe transaction", f"{review.network()}, nonce {m[9]}", "Safe", safe)
    await review.calls([(to, value, data, operation)], safe, True)
    if m[4]:
        review.details.append(("Safe tx gas", str(m[4]), None))
    review.refund(m, safe)


async def _ambire_op(
    review: Review, account: bytes, m: list[Any], message_type: bytes
) -> None:
    review.start("Ambire account", review.network(), "Account", account)
    if message_type == _OPERATION:
        review.blind = True
        review.step("Blind signing", True)
        review.warn(formats.WARNINGS["H"])
        review.details.append(("Operation hash", m[1].hex(), None))
        return

    calls = [(c[0], c[1], c[2], 0) for c in m[-2]]
    if m[1] != review.chain_id:
        raise InvalidFormatDefinition
    review.details.append(("Nonce", str(m[2]), None))

    init_code, gas_limits, pre_gas, fees, paymaster, call_data = m[3:9]
    # The account runs callData; the calls are there to be read, and must be
    # the same
    func_sig = call_data[:SC_FUNC_SIG_BYTES]
    if func_sig not in (formats.AMBIRE_BY_SENDER, formats.AMBIRE_EXECUTE):
        raise InvalidFormatDefinition
    # execute() has the signatures after the calls
    run = formats.parse("[(aub)]", call_data[SC_FUNC_SIG_BYTES:])[0]
    if [tuple(c[:3]) for c in calls] != run:
        # a lie: the account would refuse the signature
        raise ProcessError("The calls are not what callData runs")
    await review.calls(calls, account)

    gas = (
        int.from_bytes(gas_limits[:16], "big")
        + int.from_bytes(gas_limits[16:], "big")
        + pre_gas
    )
    if paymaster:
        if len(paymaster) < 20:
            raise InvalidFormatDefinition
        review.fee = review.who("Network fee paid by", paymaster[:20])
        review.details.append(("Paymaster data", paymaster[20:].hex(), None))
    else:
        fee = gas * int.from_bytes(fees[16:], "big")
        review.fee = [("Network fee, at most", review.native(fee), _AMOUNT)]
    if init_code:
        review.fee.append(("New account", "Created with this transaction", _NAME))
        review.details.append(("Init code", init_code.hex(), None))
