# Built-in ERC-7730 display formats, beside Trezor's in
# clear_signing_definitions.py, for calls the device must read without a host
# that can send definitions: those inside typed data, and everything signed
# over QR. Taken from https://github.com/ethereum/clear-signing-erc7730-registry
# (registry/{safe,aave,lifi,1inch}) and, for Ambire's own contracts, from their
# source.
#
# One format is a line, built into Trezor's DisplayFormat only when it matches:
#   selector|intent|ABI types|field|field...
# A line of text, not objects: flash is short, and this takes a third of it.
#
# ABI types, one letter each: a address, u uint256 (also narrower ones), w
# bytes32, b bytes, s string, o bool, (..) tuple, [.] array.
# A field is label:kind:path[:token], a path being parameter indexes with dots,
# a token a path or one of _TOKEN's letters. Kinds:
#   a address, r raw, t token amount, m token amount where the maximum uint256
#   means "all of it", n native currency (without a path: the call's value),
#   p Permit2's amount, unlimited at the maximum uint160,
#   d date, e Aave's interest rate mode, s LI.FI's swap steps,
#   c nested call(s) (a `calldata` field): the path is that of an array of
#   calls, or empty when the parameters are the call; "co", with its operation.
# A last field "!A", "!M" or "!H" is a warning, one of WARNINGS.

# fmt: off

from typing import TYPE_CHECKING

from .clear_signing import (
    AddressNameFormatter,
    AmountFormatter,
    Array,
    Atomic,
    BindingContext,
    ContainerPath,
    DateFormatter,
    DisplayFormat,
    DynamicLeaf,
    EnumFormatter,
    FieldDefinition,
    FieldFormatter,
    InvalidFormatDefinition,
    RawFormatter,
    TokenAmountFormatter,
    Tuple,
    make_fixed_bytes_parser,
    parse_address,
    parse_bool,
    parse_bytes,
    parse_string,
    parse_uint256,
)

if TYPE_CHECKING:
    from typing import Any, Iterator

    from trezor.messages import EthereumTokenInfo

    from .clear_signing import ABIValue

ZERO = b"\x00" * 20
# What swap contracts call the chain's own currency
_NATIVE = [ZERO, b"\xee" * 20]

FEE_COLLECTOR = b"\x94\x2f\x9c\xe5\xd9\xa3\x3a\x82\xf8\x8d\x23\x3a\xeb\x32\x92\xe6\x80\x23\x03\x48"
_WALLET = b"\x88\x80\x00\x92\xff\x47\x68\x44\xf7\x4d\xc2\xfc\x42\x79\x74\xbb\xee\x27\x94\xae"
_STK_WALLET = b"\xe5\x75\xcc\x6e\xc0\xb5\xd1\x76\x12\x7a\xc6\x1a\xd2\xd3\xd9\xd1\x9d\x1a\xa4\xa0"
_XWALLET = b"\x47\xcd\x7e\x91\xc3\xcb\xaa\xf2\x66\x36\x9f\xe8\x51\x83\x45\xfc\x4f\xc1\x29\x35"
_ADX = b"\xad\xe0\x0c\x28\x24\x4d\x5c\xe1\x7d\x72\xe4\x03\x30\xb1\xc3\x18\xcd\x12\xb7\xc3"

# Tokens on Ethereum that Trezor's list lacks: (address, symbol, decimals)
TOKENS = (
    (_WALLET, "WALLET", 18),
    (_STK_WALLET, "stkWALLET", 18),
    (_XWALLET, "xWALLET", 18),
    (_ADX, "ADX", 18),
)


class Steps(FieldFormatter):
    """The steps of a LI.FI swap. The contract can take each step's input from
    the sender, so every step is shown, one per line."""

    async def format(
        self, step: Any, msg: Any, defs: Any, path_walker: Any
    ) -> tuple[str, None, None]:
        from .helpers import address_from_bytes
        from .tokens import UNKNOWN_TOKEN

        text, token, address = await TokenAmountFormatter(
            const_token_address=step[2], native_currency_address=_NATIVE
        ).format(step[4], msg, defs, path_walker)
        if token is UNKNOWN_TOKEN and address is not None:
            text = f"{text} {address_from_bytes(address, defs.network)}"
        if not step[6]:
            text = f"{text} (mid-swap)"
        return str(text), None, None


class Calls(FieldFormatter):
    """A `calldata` field: the calls nested in this one, which are reviewed as
    calls of their own. The call is the first three parameters (callee, amount,
    data) or, with `each`, those members of every element of that parameter."""

    def __init__(self, operation: int | None, each: int | None) -> None:
        self.operation = operation
        self.each = each

    def resolve(self, params: Any) -> list[tuple[bytes, int, bytes, int]]:
        """(callee, amount, data, operation) of each nested call"""
        rows = [params] if self.each is None else params[self.each]
        op = self.operation
        return [(r[0], r[1], r[2], 0 if op is None else r[op]) for r in rows]


WARNINGS = {
    "A": "This changes who controls the account.",
    "M": "This contract can then act on its own or block your transactions.",
    "H": "Only a hash is signed. The device can't show what it does.",
}

# Changes an account makes to itself: only when the account calls itself
SAFE_SELF = """0d582f13|Add signer|au|Signer:a:0|New threshold:r:1|!A
f8dc5dd9|Remove signer|aau|Signer:a:1|New threshold:r:2|!A
e318b52b|Swap signer|aaa|Old signer:a:1|New signer:a:2|!A
694e80c3|Modify threshold|u|New threshold:r:0|!A
610b5925|Enable module|a|Module:a:0|!M
e009cfde|Disable module|aa|Module:a:1|!A
e19a9dd9|Set guard|a|Guard:a:0|!M
e068df37|Set module guard|a|Guard:a:0|!M
f08a0323|Set fallback handler|a|Handler:a:0|!M"""
AMBIRE_SELF = """0d5828d4|Change account key|aw|Key:a:0|Privilege (0 removes it):r:1|!A
bf1cb383|Try a call|aub|:c:
3628d042|Try a call|aubu|:c:
6769de82|Batch|[(aub)]|:c:0"""

# The accounts' own entry points, sent as a transaction to the account.
# execTransaction: to, value, data, operation, safeTxGas, baseGas, gasPrice,
# gasToken, refundReceiver, signatures
SAFE_EXEC = b"\x6a\x76\x12\x02"
AMBIRE_EXECUTE = b"\x61\x71\xd1\xc9"
AMBIRE_BY_SENDER = b"\xab\xc5\x34\x5e"
ENTRY_POINTS = """6a761202|Safe transaction|aubuuuuaab|:co:
d4d9bdcd|Approve Safe hash|w|Hash to approve:r:0|!H
6171d1c9|Ambire account|[(aub)]b|:c:0
abc5345e|Ambire account|[(aub)]|:c:0"""

_AAVE_V3 = """617ba037|Supply|auau|Amount to supply:t:1:0|Collateral recipient:a:2
69328dec|Withdraw|aua|Amount to withdraw:m:1:0|To recipient:a:2
a415bcad|Borrow|auuua|Amount to borrow:t:1:0|Interest rate mode:e:2|Debtor:a:4
573ade81|Repay loan|auua|Amount to repay:m:1:0|Interest rate mode:e:2|For debt holder:a:3"""
_AAVE_V2 = """e8eda9df|Supply|auau|Amount to supply:t:1:0|Collateral recipient:a:2
69328dec|Withdraw|aua|Amount to withdraw:m:1:0|To recipient:a:2"""
# swapTokensMultipleV3: ERC20ToERC20, ERC20ToNative, NativeToERC20
_LIFI = """5fd9ae2e|Swap|wssau[(aaaaubo)]|Amount to send:s:5|Minimum to receive:t:4:5.-1.3|Recipient:a:3
2c57e884|Swap|wssau[(aaaaubo)]|Amount to send:s:5|Minimum to receive:n:4|Recipient:a:3
736eac0b|Swap|wssau[(aaaaubo)]|Amount to send:n:|Swap steps:s:5|Minimum to receive:t:4:5.-1.3|Recipient:a:3"""
_ONEINCH = "07ed2379|Swap|a(aaaauuu)b|Amount to send:t:1.4:1.0|Minimum to receive:t:1.5:1.1|Beneficiary:a:1.3"
_STK = """a59f3e0c|Stake WALLET|u|Amount:t:0:W
ea598cb0|Wrap xWALLET|u|Amount:t:0:X
de0e9a3e|Unwrap stkWALLET|u|xWALLET to receive:t:0:X
4c84c1c8|Wrap all xWALLET|"""
_XW = """a59f3e0c|Stake WALLET|u|Amount:t:0:W
9b4ee064|Unstake WALLET|uo|Shares:t:0:X
8a07b419|Unstake now, with a penalty|uo|Shares:t:0:X
33cfcd3b|Withdraw unstaked|uuo|Shares:t:0:X|Unlocked on:d:1"""
_PERMIT2 = "87517c45|Approve|aauu|Spender:a:1|Amount:p:2:0|Until:d:3"
_TOKEN = {"W": _WALLET, "X": _XWALLET}


_CHAINS = (1, 10, 56, 100, 137, 8453, 42161, 43114)


def _protocols() -> Iterator[tuple[str, tuple, str]]:
    """(name, ((chain ids), address) pairs, formats)"""
    yield (
        "Aave v3",
        (
            ((1,), b"\x87\x87\x0b\xca\x3f\x3f\xd6\x33\x5c\x3f\x4c\xe8\x39\x2d\x69\x35\x0b\x4f\xa4\xe2"),
            ((10, 137, 42161, 43114), b"\x79\x4a\x61\x35\x8d\x68\x45\x59\x4f\x94\xdc\x1d\xb0\x2a\x25\x2b\x5b\x48\x14\xad"),
            ((8453,), b"\xa2\x38\xdd\x80\xc2\x59\xa7\x2e\x81\xd7\xe4\x66\x4a\x98\x01\x59\x3f\x98\xd1\xc5"),
        ),
        _AAVE_V3,
    )
    yield (
        "Aave v2",
        (((1,), b"\x7d\x27\x68\xde\x32\xb0\xb8\x0b\x7a\x34\x54\xc0\x6b\xda\xc9\x4a\x69\xdd\xc7\xa9"),),
        _AAVE_V2,
    )
    yield (
        "LI.FI",
        ((_CHAINS, b"\x12\x31\xde\xb6\xf5\x74\x9e\xf6\xce\x69\x43\xa2\x75\xa1\xd3\xe7\x48\x6f\x4e\xae"),),
        _LIFI,
    )
    yield (
        "1inch",
        ((_CHAINS, b"\x11\x11\x11\x12\x54\x21\xca\x6d\xc4\x52\xd2\x89\x31\x42\x80\xa0\xf8\x84\x2a\x65"),),
        _ONEINCH,
    )
    yield (
        "Permit2",
        ((_CHAINS, b"\x00\x00\x00\x00\x00\x22\xd4\x73\x03\x0f\x11\x6d\xde\xe9\xf6\xb4\x3a\xc7\x8b\xa3"),),
        _PERMIT2,
    )
    yield ("stkWALLET", (((1,), _STK_WALLET),), _STK)
    yield ("WALLET staking", (((1,), _XWALLET),), _XW)


def _types(s: str, i: int = 0) -> tuple[list[ABIValue], int]:
    """The ABI types written in `s` from `i` up to a closing bracket"""
    atomic: dict[str, Any] = {
        "a": parse_address,
        "u": parse_uint256,
        "w": make_fixed_bytes_parser(32),
        "o": parse_bool,
    }
    out: list[ABIValue] = []
    while i < len(s):
        c = s[i]
        i += 1
        if c in ")]":
            break
        if c in "([":
            inner, i = _types(s, i)
            out.append(Tuple(tuple(inner)) if c == "(" else Array(inner[0]))
        elif c in atomic:
            out.append(Atomic(atomic[c]))
        else:
            out.append(DynamicLeaf(parse_string if c == "s" else parse_bytes))
    return out, i


def parse(types: str, data: bytes) -> list[Any]:
    """The values of ABI-encoded `data`"""
    raw = memoryview(data)
    values = []
    offset = 0
    for t in _types(types)[0]:
        value, size = t.parse(raw, offset)
        values.append(value)
        offset += size
    return values


def _path(s: str) -> tuple:
    return tuple(int(i) for i in s.split("."))


def _field(text: str) -> FieldDefinition:
    label, kind, at = text.split(":", 2)
    token = None
    if ":" in at:
        at, token = at.split(":")
    formatter: Any
    path: Any = _path(at) if at else ()
    if kind[0] == "c":
        formatter = Calls(3 if kind == "co" else None, path[0] if path else None)
    elif kind == "s":
        formatter = Steps()
    elif kind == "e":
        formatter = EnumFormatter({1: "Stable", 2: "Variable"})
    elif kind in "tmp":
        assert token is not None
        limit = {"m": (1 << 256) - 1, "p": (1 << 160) - 1}.get(kind)
        formatter = TokenAmountFormatter(
            token_path=None if token in _TOKEN else _path(token),
            const_token_address=_TOKEN.get(token),
            native_currency_address=_NATIVE,
            threshold=limit,
            threshold_message="All" if kind == "m" else None,
        )
    elif kind == "a":
        formatter = AddressNameFormatter
    elif kind == "n":
        formatter = AmountFormatter
        path = path or ContainerPath.Value
    elif kind == "d":
        formatter = DateFormatter
    elif kind == "r":
        formatter = RawFormatter
    else:
        raise InvalidFormatDefinition
    return FieldDefinition(path, label, formatter)


def lookup(
    formats: str,
    func_sig: bytes,
    deployments: tuple = (),
    provider: str | None = None,
) -> tuple[DisplayFormat, str | None] | None:
    """The format of a function in one of the tables, and its warning"""
    selector = func_sig.hex()
    for line in formats.split("\n"):
        if not line.startswith(selector):
            continue
        _, intent, types, *fields = line.split("|")
        warning = WARNINGS[fields.pop()[1:]] if "|!" in line else None
        display_format = DisplayFormat(
            binding_context=BindingContext(deployments),
            func_sig=func_sig,
            intent=intent,
            parameter_definitions=_types(types)[0],
            field_definitions=[_field(f) for f in fields],
            provider_name=provider,
        )
        return display_format, warning
    return None


def find(func_sig: bytes, chain_id: int, address: bytes) -> DisplayFormat | None:
    """The built-in format of a protocol's function"""
    for name, deployments, formats in _protocols():
        for chains, where in deployments:
            if where == address and chain_id in chains:
                found = lookup(formats, func_sig, ((chain_id, address),), name)
                if found is not None:
                    return found[0]
    return None


# Pays the network fee of user operations (ambire-common's AMBIRE_PAYMASTER)
PAYMASTER = b"\xbb\x92\x8a\x44\xc6\x81\xf5\x7f\xb5\xfe\x7c\x13\xe6\xd1\xe0\x14\xd9\x2a\x12\x51"


def name_of(chain_id: int, address: bytes) -> str | None:
    """The name of a contract the formats know"""
    if address == FEE_COLLECTOR:
        return "Ambire gas tank"
    if address == PAYMASTER:
        return "Ambire paymaster"
    for name, deployments, _ in _protocols():
        for chains, where in deployments:
            if where == address and chain_id in chains:
                return name
    return None


def gas_tank_amount(amount: int, symbol: str) -> str:
    """The gas tank's note names a token, not its address, so not its decimals.
    Those of a dollar coin are 6, or 18 on a few chains: never read as less."""
    from trezor.strings import format_amount

    if symbol in ("USDC", "USDT", "USDC.E", "USDT.E"):
        if amount < 10**14:
            return f"{format_amount(amount, 6)} {symbol}"
    elif symbol in ("ETH", "WETH", "BNB", "POL", "AVAX", "XDAI", "DAI", "WALLET"):
        return f"{format_amount(amount, 18)} {symbol}"
    return f"{amount} base units of {symbol}"


def token(chain_id: int, address: bytes) -> EthereumTokenInfo | None:
    from trezor.messages import EthereumTokenInfo

    if chain_id == 1:
        for where, symbol, decimals in TOKENS:
            if where == address:
                return EthereumTokenInfo(
                    address=where,
                    chain_id=1,
                    symbol=symbol,
                    decimals=decimals,
                    name=symbol,
                )
    return None
