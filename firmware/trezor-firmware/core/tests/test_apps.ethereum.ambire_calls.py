# flake8: noqa: F403,F405
from common import *  # isort:skip

if not utils.BITCOIN_ONLY:
    from trezor.enums import EthereumDataType as EDT
    from trezor.messages import (
        EthereumFieldType,
        EthereumSignTx,
        EthereumStructMember,
        EthereumTypedDataStructAck,
        EthereumTypedDataValueAck,
    )
    from trezor.wire import DataError, ProcessError, context

    from apps.ethereum import ambire_calls, ambire_formats, clear_signing
    from apps.ethereum.definitions import Definitions
    from apps.ethereum.helpers import address_from_bytes, keccak256
    from apps.ethereum.sign_typed_data import TypedDataEnvelope

# All addresses are made up, except the public contracts'
ACCOUNT = b"\x11" * 20
BOB = b"\x22" * 20
ROUTER = b"\x33" * 20
ZERO = b"\x00" * 20
USDC = bytes.fromhex("a0b86991c6218b36c1d19d4a2e9eb0ce3606eb48")
MULTISEND = bytes.fromhex("9641d764fc13c8b624c04430c7356c1c7c8102e2")
MULTISEND_1_5 = bytes.fromhex("a83c336b20401af773b6219ba5027174338d1836")
AAVE = bytes.fromhex("87870bca3f3fd6335c3f4ce8392d69350b4fa4e2")
LIFI = bytes.fromhex("1231deb6f5749ef6ce6943a275a1d3e7486f4eae")
WALLET = bytes.fromhex("88800092ff476844f74dc2fc427974bbee2794ae")
MAX = (1 << 256) - 1


def w(v) -> bytes:
    return (
        v.to_bytes(32, "big") if isinstance(v, int) else b"\x00" * (32 - len(v)) + v
    )


def dyn(b: bytes) -> bytes:
    return w(len(b)) + b + b"\x00" * (-len(b) % 32)


def args(*values) -> bytes:
    """ABI encoding: int, address (20 bytes), ("dyn", encoded body)"""
    head, tail = b"", b""
    for v in values:
        if isinstance(v, tuple):
            head += w(32 * len(values) + len(tail))
            tail += v[1]
        else:
            head += w(v)
    return head + tail


def calls_body(calls) -> bytes:
    """Transaction[]"""
    head, tail = b"", b""
    for to, value, data in calls:
        head += w(32 * len(calls) + len(tail))
        tail += args(to, value, ("dyn", dyn(data)))
    return w(len(calls)) + head + tail


def transfer(to: bytes, amount: int) -> bytes:
    return b"\xa9\x05\x9c\xbb" + args(to, amount)


def approve(to: bytes, amount: int) -> bytes:
    return b"\x09\x5e\xa7\xb3" + args(to, amount)


def multisend(*legs, tail=b"") -> bytes:
    packed = b""
    for op, to, value, data in legs:
        packed += bytes([op]) + to + w(value) + w(len(data)) + data
    return b"\x8d\x80\xff\x0a" + args(("dyn", dyn(packed + tail)))


def execute(calls) -> bytes:
    return b"\x61\x71\xd1\xc9" + args(
        ("dyn", calls_body(calls)), ("dyn", dyn(b"\x01" * 66))
    )


def exec_safe(to, value, data, op, gas_price=0) -> bytes:
    return b"\x6a\x76\x12\x02" + args(
        to, value, ("dyn", dyn(data)), op, 0, 7, gas_price, ZERO, BOB, ("dyn", dyn(b""))
    )


def addr(a: bytes) -> str:
    return address_from_bytes(a)


@unittest.skipUnless(not utils.BITCOIN_ONLY, "altcoin")
class TestAmbireCalls(unittest.TestCase):
    def review(self, rows, safe=True, chain_id=1, account=ACCOUNT):
        r = ambire_calls.Review(
            chain_id, Definitions.from_encoded(None, None, chain_id), me=account
        )
        await_result(r.calls(rows, account, safe))
        return r.pages

    def titles(self, pages):
        """Titles of the pages; "!" for warnings, "data" for raw data"""
        return [
            p[0] if len(p) == 3 else "!" if isinstance(p[1], str) else "data"
            for p in pages
        ]

    def rows(self, page) -> dict:
        return {r[0]: r[1] for r in page[2]}

    def assertUnknown(self, pages, data, n=0):
        self.assertIn(pages[-2][0], ("Unknown call", "Delegate call"))
        self.assertEqual(pages[-1], ("Call data", data))

    def test_erc20(self):
        pages = self.review([(USDC, 0, transfer(BOB, 1_500_000), 0)])
        self.assertEqual(pages, [("Send", None, [("Amount", "1.5 USDC", ambire_calls._AMOUNT), ("To", addr(BOB), ambire_calls._HEX)])])
        pages = self.review([(USDC, 0, approve(LIFI, MAX), 0)])
        rows = self.rows(pages[0])
        self.assertEqual(rows["Spender"], "LI.FI")
        self.assertTrue(rows["Amount"].endswith(" USDC"))
        # an unknown token shows its contract
        pages = self.review([(ROUTER, 0, transfer(BOB, 5), 0)])
        self.assertEqual(self.rows(pages[0])["Unknown token"], addr(ROUTER))
        # native currency sent along with a call is shown
        pages = self.review([(USDC, 10**18, transfer(BOB, 5), 0)])
        self.assertEqual(self.rows(pages[0])["Value sent"], "1 ETH")
        # to itself
        pages = self.review([(USDC, 0, transfer(ACCOUNT, 5), 0)])
        self.assertEqual(self.rows(pages[0])["To"], "This account")
        pages = self.review([(WALLET, 0, transfer(BOB, 10**18), 0)])
        self.assertEqual(self.rows(pages[0])["Amount"], "1 WALLET")
        # Ethereum's token is not another chain's
        pages = self.review([(WALLET, 0, transfer(BOB, 10**18), 0)], chain_id=10)
        self.assertIn("Unknown token", self.rows(pages[0]))

    def test_dirty_or_short_arguments(self):
        good = transfer(BOB, 5)
        for data in (good[:-1], good[:4], good[:3], good[:4] + b"\x01" + good[5:]):
            pages = self.review([(USDC, 0, data, 0)])
            self.assertUnknown(pages, data)

    def test_send_and_cancel(self):
        pages = self.review([(BOB, 10**18, b"", 0)])
        self.assertEqual(self.rows(pages[0]), {"Amount": "1 ETH", "To": addr(BOB)})
        for to in (ACCOUNT, ZERO):
            self.assertEqual(self.titles(self.review([(to, 0, b"", 0)])), ["No action"])
        # value to the zero address is no cancellation
        self.assertEqual(self.titles(self.review([(ZERO, 1, b"", 0)])), ["Send"])

    def test_unknown(self):
        data = b"\xde\xad\xbe\xef" + b"\x07" * 40
        pages = self.review([(ROUTER, 3 * 10**18, data, 0)])
        self.assertUnknown(pages, data)
        rows = self.rows(pages[0])
        self.assertEqual(rows["Contract"], addr(ROUTER))
        self.assertEqual(rows["Value sent"], "3 ETH")

    def test_delegate_calls(self):
        data = transfer(BOB, 5)
        # never decoded, whatever the data looks like
        pages = self.review([(USDC, 0, data, 1)])
        self.assertEqual(self.titles(pages), ["!", "Delegate call", "data"])
        self.assertEqual(pages[0][1], addr(USDC))
        self.assertUnknown(pages, data)
        # nor for a MultiSend lookalike, a value, another operation or function
        batch = multisend((0, USDC, 0, data))
        for row in (
            (ROUTER, 0, batch, 1),
            (MULTISEND, 1, batch, 1),
            (MULTISEND, 0, batch, 2),
            (MULTISEND, 0, b"\x00" + batch[1:], 1),
            (MULTISEND, 0, b"", 1),
        ):
            pages = self.review([row])
            self.assertEqual(self.titles(pages)[:2], ["!", "Delegate call"])
        # a plain call to MultiSend does not run as the Safe
        self.assertUnknown(self.review([(MULTISEND, 0, batch, 0)]), batch)

    def test_multisend(self):
        batch = multisend(
            (0, USDC, 0, approve(AAVE, 100)),
            (0, BOB, 10**18, b""),
            (1, ROUTER, 0, b"\x01\x02\x03\x04"),
        )
        pages = self.review([(MULTISEND, 0, batch, 1)])
        self.assertEqual(self.titles(pages), ["Approve", "Send", "!", "Delegate call", "data"])
        self.assertEqual(pages[0][1], "1 of 3")
        self.assertEqual(pages[3][1], "3 of 3")
        # nested batches
        outer = multisend((0, BOB, 1, b""), (1, MULTISEND, 0, batch))
        pages = self.review([(MULTISEND, 0, outer, 1)])
        self.assertEqual(pages[1][1], "2.1 of 2.3")

    def test_multisend_malformed(self):
        """A batch is shown whole or not at all"""
        leg = (0, USDC, 0, transfer(BOB, 5))
        whole = multisend(leg)
        long_leg = bytes([0]) + USDC + w(0) + w(69) + transfer(BOB, 5)
        for data in (
            multisend(leg, tail=b"\x00"),
            multisend(leg, tail=b"\x00" * 84),
            multisend(tail=long_leg),
            multisend(tail=bytes([0]) + USDC + w(0) + w(MAX)),
            whole[:-32],
        ):
            pages = self.review([(MULTISEND, 0, data, 1)])
            self.assertEqual(self.titles(pages), ["!", "Delegate call", "data"])
            self.assertUnknown(pages, data)

    def test_multisend_zero_address(self):
        """In version 1.5.0 the zero address is the Safe itself"""
        change = b"\x69\x4e\x80\xc3" + args(1)
        batch = multisend((0, ZERO, 0, change))
        pages = self.review([(MULTISEND_1_5, 0, batch, 1)])
        self.assertEqual(self.titles(pages), ["!", "Modify threshold"])
        pages = self.review([(MULTISEND, 0, batch, 1)])
        self.assertEqual(self.titles(pages), ["Unknown call", "data"])

    def test_own_calls(self):
        add = b"\x0d\x58\x2f\x13" + args(BOB, 2)
        pages = self.review([(ACCOUNT, 0, add, 0)])
        self.assertEqual(self.titles(pages), ["!", "Add signer"])
        rows = self.rows(pages[1])
        self.assertEqual((rows["Signer"], rows["New threshold"]), (addr(BOB), "2"))
        # another Safe's owner change is not this one's
        self.assertUnknown(self.review([(ROUTER, 0, add, 0)]), add)
        # the account's kind matters, and an unknown call to itself is a warning
        pages = self.review([(ACCOUNT, 0, add, 0)], safe=False)
        self.assertEqual(self.titles(pages), ["!", "Unknown call", "data"])
        # an account is no token
        pages = self.review([(ACCOUNT, 0, transfer(BOB, 5), 0)])
        self.assertEqual(self.titles(pages), ["!", "Unknown call", "data"])
        key = b"\x0d\x58\x28\xd4" + args(BOB, 1)
        pages = self.review([(ACCOUNT, 0, key, 0)], safe=False)
        self.assertEqual(self.titles(pages), ["!", "Change account key"])

    def test_protocols(self):
        supply = b"\x61\x7b\xa0\x37" + args(USDC, 10**6, ACCOUNT, 0)
        pages = self.review([(AAVE, 0, supply, 0)])
        rows = self.rows(pages[0])
        self.assertEqual(rows["App"], "Aave v3")
        self.assertEqual(rows["Amount to supply"], "1 USDC")
        self.assertEqual(rows["Collateral recipient"], "This account")
        # only at Aave's address, on its chain
        self.assertUnknown(self.review([(ROUTER, 0, supply, 0)]), supply)
        self.assertUnknown(self.review([(AAVE, 0, supply, 0)], chain_id=10), supply)
        withdraw = b"\x69\x32\x8d\xec" + args(USDC, MAX, BOB)
        pages = self.review([(AAVE, 0, withdraw, 0)])
        self.assertEqual(self.rows(pages[0])["Amount to withdraw"], "All USDC")

    def test_lifi_shows_every_step(self):
        def step(token, amount, deposit):
            return args(ROUTER, ROUTER, token, WALLET, amount, ("dyn", dyn(b"")), deposit)

        steps = [step(USDC, 10**6, 1), step(ROUTER, 9, 1)]
        body = w(2) + w(64) + w(64 + len(steps[0])) + steps[0] + steps[1]
        data = b"\x5f\xd9\xae\x2e" + args(
            0, ("dyn", dyn(b"a")), ("dyn", dyn(b"b")), BOB, 10**18, ("dyn", body)
        )
        rows = self.rows(self.review([(LIFI, 0, data, 0)])[0])
        self.assertEqual(rows["Amount to send"], "1 USDC\n9 Wei UNKN " + addr(ROUTER))
        self.assertEqual(rows["Minimum to receive"], "1 WALLET")
        self.assertEqual(rows["Recipient"], addr(BOB))

    def test_nested_accounts(self):
        inner = execute([(USDC, 0, transfer(BOB, 5)), (BOB, 1, b"")])
        data = exec_safe(ROUTER, 0, inner, 0)
        pages = self.review([(BOB, 0, data, 0)])
        self.assertEqual(
            self.titles(pages),
            ["Safe transaction", "Ambire account", "Send", "Send"],
        )
        # too deep: raw, not dropped
        for _ in range(4):
            data = execute([(ROUTER, 0, data)])
        pages = self.review([(ROUTER, 0, data, 0)])
        self.assertEqual(self.titles(pages)[-2:], ["Unknown call", "data"])

    def test_undecodable_inner_call_keeps_the_rest(self):
        bad = transfer(BOB, 5)[:-1]
        pages = self.review(
            [(BOB, 0, execute([(USDC, 0, bad), (USDC, 0, transfer(BOB, 7))]), 0)]
        )
        self.assertEqual(
            self.titles(pages), ["Ambire account", "Unknown call", "data", "Send"]
        )

    def test_gas_tank(self):
        tank = ambire_formats.FEE_COLLECTOR
        note = args(("dyn", dyn(b"gasTank")), 1234, ("dyn", dyn(b"USDC")))
        pages = self.review([(tank, 0, note, 0)], safe=False)
        self.assertEqual(self.titles(pages), ["Pay fee"])
        self.assertEqual(self.rows(pages[0])["Fee"], "0.001234 USDC")
        # never less than it is: 18 decimals on some chains, or an unknown token
        f = ambire_formats.gas_tank_amount
        self.assertEqual(f(10**18, "USDC"), "1000000000000000000 base units of USDC")
        self.assertEqual(f(5, "ABC"), "5 base units of ABC")
        self.assertEqual(f(10**16, "ETH"), "0.01 ETH")
        for bad in (
            args(("dyn", dyn(b"gasTanks")), 1, ("dyn", dyn(b"USDC"))),
            args(("dyn", dyn(b"gasTank")), 1, ("dyn", dyn(b"0 USDC only"))),
            args(("dyn", dyn(b"gasTank")), 1, ("dyn", dyn(b"\xff\xfe"))),
        ):
            self.assertUnknown(self.review([(tank, 0, bad, 0)], safe=False), bad)
        pages = self.review([(tank, 5 * 10**17, b"", 0)], safe=False)
        self.assertEqual(self.rows(pages[0])["To"], "Ambire gas tank")

    def test_refund(self):
        def pages(price, token=ZERO):
            r = ambire_calls.Review(1, Definitions.from_encoded(None, None, 1))
            r.refund([0, 0, b"", 0, 0, 50_000, price, token, ZERO], ACCOUNT)
            return r.pages

        self.assertEqual(pages(0), [])
        p = pages(10**9)
        self.assertEqual(self.titles(p), ["!", "Gas refund"])
        self.assertEqual(self.rows(p[1])["Refund, up to about"], "0.0001 ETH")
        self.assertEqual(self.rows(p[1])["Paid to"], "Whoever sends it")
        self.assertEqual(self.rows(p[1])["Paid by"], addr(ACCOUNT))
        self.assertEqual(self.rows(pages(1, ROUTER)[1])["Unknown token"], addr(ROUTER))
        # a price per gas that drains the Safe is seen as such
        p = pages(20 * 10**6, USDC)
        self.assertEqual(self.rows(p[1])["Refund, up to about"], "2,000,000 USDC")

    def test_host_definitions(self):
        """The host is asked for the format of an unknown call, if it answers;
        one the firmware can't read is as good as none"""
        asked = []

        async def request(chain_id, address, func_sig):
            asked.append((chain_id, address, func_sig))
            f = clear_signing.DisplayFormat(
                clear_signing.BindingContext([(1, where)]), b"\xde\xad\xbe\xef", "Tick",
                [clear_signing.Atomic(clear_signing.make_int_parser(24))],
                [clear_signing.FieldDefinition((0,), "Lower", clear_signing.RawFormatter)],
                "Some App",
            )
            return None, f

        data = b"\xde\xad\xbe\xef" + w(MAX)
        saved = clear_signing.request_definitions
        clear_signing.request_definitions = request
        try:
            for where, known in ((ROUTER, True), (BOB, False)):
                r = ambire_calls.Review(1, Definitions.from_encoded(None, None, 1), True, ACCOUNT)
                await_result(r.calls([(ROUTER, 0, data, 0)], ACCOUNT))
                self.assertEqual(asked.pop(), (1, ROUTER, data[:4]))
                self.assertEqual(r.blind, not known)
                if known:
                    self.assertEqual(self.rows(r.pages[0]), {"Lower": "-1", "App": "Some App"})
            self.assertUnknown(self.review([(ROUTER, 0, data, 0)]), data)
            self.assertEqual(asked, [])
        finally:
            clear_signing.request_definitions = saved

    def ask(self, row, definitions):
        """The review with a host that answers every request with these"""
        from trezor.messages import EthereumDefinitionAck

        async def answer(req, _expected):
            return EthereumDefinitionAck(definitions=definitions)

        saved = context.call
        context.call = answer
        try:
            r = ambire_calls.Review(1, Definitions.from_encoded(None, None, 1), True, ACCOUNT)
            await_result(r.calls([row], ACCOUNT))
            return r
        finally:
            context.call = saved

    def test_junk_definitions(self):
        """as good as none"""
        from trezor.messages import EthereumDefinitions

        junk = EthereumDefinitions(encoded_token=b"junk", encoded_display_format=b"junk")
        call = b"\x61\x7b\xa0\x37" + w(BOB) + w(5) + w(ACCOUNT) + w(0)
        for definitions in (None, junk):
            r = self.ask((AAVE, 0, call, 0), definitions)
            self.assertEqual(r.pages[0][0], "Supply")
            self.assertEqual(self.rows(r.pages[0])["Unknown token"], addr(BOB))
            data = b"\xde\xad\xbe\xef" + w(1)
            self.assertUnknown(self.ask((ROUTER, 0, data, 0), definitions).pages, data)

    def steps(self, rows, account=ACCOUNT):
        r = ambire_calls.Review(1, Definitions.from_encoded(None, None, 1), me=account)
        await_result(r.calls(rows, account, True))
        return r

    def test_steps_tell_all_that_moves(self):
        empty = b"\xab\xc5\x34\x5e" + w(32) + w(0)
        r = self.steps([(ROUTER, 100 * 10**18, empty, 0)])
        self.assertEqual(r.steps[0], ("Ambire account 100 ETH", False, ""))
        # native currency beside a token
        r = self.steps([(USDC, 5 * 10**18, transfer(BOB, 10**6), 0)])
        self.assertEqual(r.steps, [("Send 1 USDC + 5 ETH", False, "")])
        # a hash approved from inside is as blind as one at the top
        r = self.steps([(BOB, 1, b"", 0), (ROUTER, 0, b"\xd4\xd9\xbd\xcd" + b"\x07" * 32, 0)])
        self.assertTrue(r.blind)
        self.assertEqual([s[1:] for s in r.steps], [(False, "1"), (True, "2")])

    def test_raw_text_is_no_name(self):
        """Text from the call must not look like a name the firmware gives"""
        f = clear_signing.DisplayFormat(
            None, b"\xde\xad\xbe\xef", "Swap",
            [clear_signing.DynamicLeaf(clear_signing.parse_string), clear_signing.Atomic(clear_signing.parse_uint256)],
            [
                clear_signing.FieldDefinition((0,), "To", clear_signing.RawFormatter),
                clear_signing.FieldDefinition((1, (-20,)), "Packed", clear_signing.AddressNameFormatter),
            ],
        )
        text = b"This Safe"
        data = f.func_sig + w(64) + w((1 << 255) | int.from_bytes(BOB, "big")) + w(len(text)) + text + bytes(23)
        r = ambire_calls.Review(1, Definitions.from_encoded(None, None, 1), me=ACCOUNT)
        await_result(r.format(f, (ROUTER, 0, data, 0), ACCOUNT, None, "", 0))
        self.assertEqual(r.pages[0][2][0], ("To", "This Safe", ambire_calls._HEX))
        self.assertEqual(r.pages[0][2][1], ("Packed", addr(BOB), ambire_calls._HEX))

    def test_step_has_every_amount_sent(self):
        amount = lambda n, label, token: clear_signing.FieldDefinition(
            (n,), label, clear_signing.TokenAmountFormatter(const_token_address=token)
        )
        f = clear_signing.DisplayFormat(
            None, b"\xde\xad\xbe\xef", "Add",
            [clear_signing.Atomic(clear_signing.parse_uint256)] * 3
            + [clear_signing.DynamicLeaf(clear_signing.parse_string)],
            [
                amount(0, "Amount A", ROUTER), amount(1, "Amount B", USDC),
                amount(2, "Minimum to receive", USDC),
                clear_signing.FieldDefinition((3,), "Recipient", clear_signing.AddressNameFormatter),
            ],
        )
        data = f.func_sig + w(1) + w(10**11) + w(5) + w(128) + w(9) + b"This Safe" + bytes(23)
        r = ambire_calls.Review(1, Definitions.from_encoded(None, None, 1), me=ACCOUNT)
        await_result(r.format(f, (ROUTER, 0, data, 0), ACCOUNT, None, "", 0))
        self.assertEqual(r.steps[0][0], "Add 1 Wei UNKN + 100,000 USDC")
        self.assertIn(("Recipient", "This Safe", ambire_calls._HEX), r.pages[0][2])

    def test_unlimited_in_a_list(self):
        f = clear_signing.DisplayFormat(
            None, b"\xde\xad\xbe\xef", "Approve",
            [clear_signing.Array(clear_signing.Atomic(clear_signing.parse_uint256))],
            [clear_signing.FieldDefinition((0,), "Amounts", clear_signing.TokenAmountFormatter(const_token_address=USDC, threshold=MAX))],
        )
        for values, text in (([MAX], "Unlimited USDC"), ([10**6, MAX], "1 USDC\nUnlimited USDC")):
            data = f.func_sig + w(32) + w(len(values)) + b"".join(w(v) for v in values)
            r = ambire_calls.Review(1, Definitions.from_encoded(None, None, 1), me=ACCOUNT)
            await_result(r.format(f, (ROUTER, 0, data, 0), ACCOUNT, None, "", 0))
            self.assertEqual(r.pages[0][2][0], ("Amounts", text, ambire_calls._WARN))
            self.assertTrue(r.steps[0][1])

    def test_approve_hash(self):
        data = b"\xd4\xd9\xbd\xcd" + w(7)
        pages = self.review([(ROUTER, 0, data, 0)])
        self.assertEqual(self.titles(pages), ["!", "Approve Safe hash"])

    def test_impostor(self):
        """A contract with an account's function is not called the user's"""
        inner = execute([(USDC, 0, transfer(ROUTER, 5))])
        pages = self.review([(ROUTER, 10**19, inner, 0)])
        rows = self.rows(pages[0])
        self.assertEqual(rows["Value sent"], "10 ETH")
        self.assertIn("Account (check it's yours)", rows)
        self.assertFalse("This account" in self.rows(pages[1])["To"])
        # the user's own needs no such row, and every page has rows
        pages = self.review([(ACCOUNT, 0, inner, 0)], safe=False)
        self.assertFalse("Account (check it's yours)" in self.rows(pages[0]))
        by_self = b"\x67\x69\xde\x82" + args(("dyn", calls_body([(BOB, 1, b"")])))
        pages += self.review([(ACCOUNT, 0, by_self, 0)], safe=False)
        for p in pages:
            self.assertTrue(len(p) != 3 or len(p[2]) > 0)

    def test_aliased_calls(self):
        """Many array elements at one offset: raw, not thousands of pages"""
        n = 400
        body = w(n) + w(32 * n) * n + args(BOB, 1, ("dyn", dyn(b"")))
        data = b"\xab\xc5\x34\x5e" + args(("dyn", body))
        data = execute([(ROUTER, 0, data[:6000])])[:6144]
        self.assertTrue(len(self.review([(ROUTER, 0, data, 0)])) < 10)
        r = ambire_calls.Review(1, Definitions.from_encoded(None, None, 1))
        with self.assertRaises(clear_signing.InvalidFormatDefinition):
            await_result(r.calls([(BOB, 1, b"", 0)] * 301, ACCOUNT))

    def test_permit2(self):
        permit2 = bytes.fromhex("000000000022d473030f116ddee9f6b43ac78ba3")
        data = b"\x87\x51\x7c\x45" + args(USDC, BOB, (1 << 160) - 1, 1_800_000_000)
        rows = self.rows(self.review([(permit2, 0, data, 0)])[0])
        self.assertEqual(rows["Spender"], addr(BOB))
        self.assertTrue(rows["Amount"].endswith(" USDC") and rows["Amount"][0] == "U")
        # an expiry in the year 67561, whose 16-bit year reads as 2025
        for forever in (2069882726400, (1 << 48) - 1):
            data = data[:-32] + w(forever)
            rows = self.rows(self.review([(permit2, 0, data, 0)])[0])
            self.assertEqual(rows["Until"], "After year 6000")

    def test_top_level_value(self):
        """A 1inch swap can take ETH beside the token, as much as it promises
        to return: the amount sent must still be shown"""
        router = bytes.fromhex("111111125421ca6dc452d289314280a0f8842a65")
        head = args(ROUTER, USDC, b"\xee" * 20, ROUTER, BOB, 10**8, 5 * 10**18, 2)
        data = b"\x07\xed\x23\x79" + head + w(32 * 9) + dyn(b"")
        rows = self.rows(self.review([(router, 5 * 10**18, data, 0)])[0])
        self.assertEqual(rows["Value sent"], "5 ETH")
        self.assertEqual(rows["Amount to send"], "100 USDC")

    def test_overview(self):
        """The first page lists every call, and says when it cannot"""
        shown = []

        async def confirm(_br, title, rows, where=None, **_kw):
            shown.append((title, rows))

        from trezor.ui import layouts

        saved = layouts.confirm_properties
        layouts.confirm_properties = confirm
        try:
            for n in (1, 3, 11):
                shown.clear()
                r = ambire_calls.Review(1, Definitions.from_encoded(None, None, 1), me=ACCOUNT)
                r.start("Safe transaction", "Ethereum", "Safe", ACCOUNT)
                rows = [(USDC, 0, approve(BOB, MAX), 0)] + [(BOB, 1, b"", 0)] * (n - 1)
                await_result(r.calls(rows, ACCOUNT, True))
                await_result(r.show())
                title, lines = shown[0]
                self.assertEqual(lines[0], ("Safe", ambire_calls._short(addr(ACCOUNT)), ambire_calls._HEX))
                self.assertEqual(r.addresses, [("Safe", addr(ACCOUNT), None)])
                self.assertEqual(lines[1][0], "Action" if n == 1 else f"{n} actions")
                self.assertEqual(lines[1][2], ambire_calls._WARN)  # unlimited
                self.assertEqual(len(lines), {1: 2, 3: 4, 11: 10}[n])
                if n == 11:
                    self.assertEqual(lines[-1][1], "and 3 more")
                self.assertEqual(len(shown), n + 1)
        finally:
            layouts.confirm_properties = saved

    def test_names_only_for_known_addresses(self):
        """An address stands behind a name only when the firmware knows it"""
        r = ambire_calls.Review(1, Definitions.from_encoded(None, None, 1), me=ACCOUNT)
        self.assertEqual(len(r.who("To", ACCOUNT, BOB)), 1)
        self.assertEqual(r.who("To", ROUTER, BOB), [("To", addr(ROUTER), ambire_calls._HEX)])
        rows = r.who("To", BOB, BOB)
        self.assertEqual((rows[0][1], rows[1][1]), ("The same account", addr(BOB)))
        # nor is an account known when the signer's own is not
        r = ambire_calls.Review(1, Definitions.from_encoded(None, None, 1))
        self.assertEqual(r.who("To", ROUTER), [("To", addr(ROUTER), ambire_calls._HEX)])

    def test_transaction(self):
        """execute() sent as a transaction: all is decoded before any page"""
        shown = []

        async def show(self):
            shown.append(self.pages)
            raise EOFError  # stop before the summary, which needs a display

        saved = ambire_calls.Review.show
        ambire_calls.Review.show = show
        try:
            msg = EthereumSignTx(
                gas_price=b"\x01", gas_limit=b"\x01", chain_id=1,
                to=ACCOUNT.hex(), address_n=[], data_length=0,
            )
            defs = Definitions.from_encoded(None, None, 1)

            def confirm(data, to=ACCOUNT):
                return await_result(
                    ambire_calls.try_confirm(data, to, BOB, msg, defs, "1 ETH")
                )

            with self.assertRaises(EOFError):
                confirm(execute([(USDC, 0, transfer(BOB, 5))]))
            self.assertEqual(self.titles(shown[0]), ["Ambire account", "Send"])
            self.assertEqual(self.rows(shown[0][0])["Account (check it's yours)"], addr(ACCOUNT))
            # not decodable, or not an account's: Trezor's own flow takes over
            for data in (execute([])[:40], transfer(BOB, 5), b"", b"\x61\x71"):
                self.assertFalse(confirm(data))
            self.assertFalse(confirm(execute([]), b""))
            self.assertEqual(len(shown), 1)
        finally:
            ambire_calls.Review.show = saved


TYPES = {
    "address": (EDT.ADDRESS, None),
    "bytes": (EDT.BYTES, None),
    "bytes32": (EDT.BYTES, 32),
    "string": (EDT.STRING, None),
    "uint8": (EDT.UINT, 1),
    "uint256": (EDT.UINT, 32),
}


FUNCTIONS = """addOwnerWithThreshold(address,uint256)
removeOwner(address,address,uint256)
swapOwner(address,address,address)
changeThreshold(uint256)
enableModule(address)
disableModule(address,address)
setGuard(address)
setModuleGuard(address)
setFallbackHandler(address)
setAddrPrivilege(address,bytes32)
tryCatch(address,uint256,bytes)
tryCatchLimit(address,uint256,bytes,uint256)
executeBySelf((address,uint256,bytes)[])
execTransaction(address,uint256,bytes,uint8,uint256,uint256,uint256,address,address,bytes)
approveHash(bytes32)
execute((address,uint256,bytes)[],bytes)
executeBySender((address,uint256,bytes)[])
supply(address,uint256,address,uint16)
withdraw(address,uint256,address)
borrow(address,uint256,uint256,uint16,address)
repay(address,uint256,uint256,address)
deposit(address,uint256,address,uint16)
withdraw(address,uint256,address)
swapTokensMultipleV3ERC20ToERC20(bytes32,string,string,address,uint256,(address,address,address,address,uint256,bytes,bool)[])
swapTokensMultipleV3ERC20ToNative(bytes32,string,string,address,uint256,(address,address,address,address,uint256,bytes,bool)[])
swapTokensMultipleV3NativeToERC20(bytes32,string,string,address,uint256,(address,address,address,address,uint256,bytes,bool)[])
swap(address,(address,address,address,address,uint256,uint256,uint256),bytes)
approve(address,address,uint160,uint48)
enter(uint256)
wrap(uint256)
unwrap(uint256)
wrapAll()
enter(uint256)
leave(uint256,bool)
rageLeave(uint256,bool)
withdraw(uint256,uint256,bool)""".split("\n")


@unittest.skipUnless(not utils.BITCOIN_ONLY, "altcoin")
class TestAmbireFormats(unittest.TestCase):
    def test_tables(self):
        """Every line builds, and its selector and types are the function's"""
        f = ambire_formats
        lines = "\n".join(
            (f.SAFE_SELF, f.AMBIRE_SELF, f.ENTRY_POINTS, f._AAVE_V3, f._AAVE_V2, f._LIFI, f._ONEINCH, f._PERMIT2, f._STK, f._XW)
        ).split("\n")
        self.assertEqual(len(lines), len(FUNCTIONS))
        letters = (("address", "a"), ("bytes32", "w"), ("bytes", "b"), ("string", "s"), ("bool", "o"), ("uint256", "u"), ("uint160", "u"), ("uint48", "u"), ("uint16", "u"), ("uint8", "u"), (",", ""))
        for line, function in zip(lines, FUNCTIONS):
            selector = keccak256(function.encode()).get_digest()[:4]
            self.assertEqual(line[:8], selector.hex())
            types = function[function.index("(") + 1 : -1]
            for name, letter in letters:
                types = types.replace(name, letter)
            # (x)[] is written [(x)]
            if types.endswith("[]"):
                i = types.index("(")
                types = types[:i] + "[" + types[i:-2] + "]"
            elif types.startswith("(") and "[]" in types:
                types = "[" + types.replace("[]", "]")
            self.assertEqual(line.split("|")[2], types)
            self.assertIsNotNone(f.lookup(line, selector))


def self_titles(r):
    return [p[0] if len(p) == 3 else "!" for p in r.review.pages]


class Host:
    """Answers with the message's values, and counts the requests for each"""

    def __init__(self, values):
        self.values = values
        self.asked = {}

    async def call(self, msg, _expected):
        key = tuple(msg.member_path)
        self.asked[key] = self.asked.get(key, 0) + 1
        v = self.values
        for i in msg.member_path:
            v = v[i]
        if isinstance(v, list):
            v = len(v).to_bytes(2, "big")
        return EthereumTypedDataValueAck(value=v)


@unittest.skipUnless(not utils.BITCOIN_ONLY, "altcoin")
class TestAmbireTypedData(unittest.TestCase):
    def tearDown(self):
        context.CURRENT_CONTEXT = None

    def struct(self, text):
        members = []
        for m in text.split(","):
            t, name = m.split(" ")
            if t.endswith("[]"):
                entry = EthereumFieldType(data_type=EDT.STRUCT, size=3, struct_name=t[:-2])
                ft = EthereumFieldType(data_type=EDT.ARRAY, entry_type=entry)
            else:
                ft = EthereumFieldType(data_type=TYPES[t][0], size=TYPES[t][1])
            members.append(EthereumStructMember(type=ft, name=name))
        return EthereumTypedDataStructAck(members=members)

    def decode(self, primary, types, domain, message, v4=True):
        e = TypedDataEnvelope(primary, v4)
        e.types = {k: self.struct(v) for k, v in types.items()}
        self.host = Host([domain, message])
        context.CURRENT_CONTEXT = self.host
        return await_result(ambire_calls.typed_data(e, None))

    SAFE = {
        "EIP712Domain": "uint256 chainId,address verifyingContract",
        "SafeTx": "address to,uint256 value,bytes data,uint8 operation,uint256 safeTxGas,uint256 baseGas,uint256 gasPrice,address gasToken,address refundReceiver,uint256 nonce",
    }

    def safe_message(self, op=0):
        return [USDC, w(0), transfer(BOB, 5), bytes([op]), w(0), w(0), w(0), ZERO, ZERO, w(42)]

    def test_safe(self):
        r = self.decode("SafeTx", self.SAFE, [w(1), ACCOUNT], self.safe_message())
        self.assertEqual([p[0] for p in r.review.pages], ["Safe transaction", "Send"])
        self.assertEqual(r.review.pages[0][1], "Ethereum, nonce 42")
        self.assertEqual(r.review.pages[0][2][0], ("Safe", ambire_calls._short(addr(ACCOUNT)), ambire_calls._HEX))
        # the hash is Safe's getTransactionHash, computed here the contract's way
        k = lambda b: keccak256(b).get_digest()
        self.assertEqual(
            r.domain_hash,
            k(bytes.fromhex("47e79534a245952e8b16893a336b85a3d9ea9fa8c573f3d803afb92a79469218") + w(1) + w(ACCOUNT)),
        )
        self.assertEqual(
            r.message_hash,
            k(
                bytes.fromhex("bb8310d486368db6bd6f849402fdd73ad53d316b5a4b2644ad6efe0f941286d8")
                + w(USDC) + w(0) + k(transfer(BOB, 5)) + w(0) * 6 + w(42)
            ),
        )
        # what is shown is what is hashed: each value was asked for once
        self.assertEqual(set(self.host.asked.values()), {1})
        self.assertEqual(len(self.host.asked), 12)

    def test_safe_not_canonical(self):
        """Another type, domain or operation: shown field by field"""
        ok = ([w(1), ACCOUNT], self.safe_message())
        swapped = dict(self.SAFE)
        swapped["SafeTx"] = swapped["SafeTx"].replace("address gasToken,address refundReceiver", "address refundReceiver,address gasToken")
        self.assertIsNone(self.decode("SafeTx", swapped, *ok))
        no_chain = dict(self.SAFE)
        no_chain["EIP712Domain"] = "address verifyingContract"
        self.assertIsNone(self.decode("SafeTx", no_chain, [ACCOUNT], ok[1]))
        # the host cannot turn the review off and get the same signature
        r = self.decode("SafeTx", self.SAFE, *ok, v4=False)
        self.assertEqual(r.review.pages[1][0], "Send")
        with self.assertRaises(ProcessError):
            self.decode("SafeTx", self.SAFE, ok[0], self.safe_message(op=2))

    def test_member_name_spelling_several(self):
        """One member whose name spells the others has the same type string"""
        fields = self.SAFE["SafeTx"]
        types = dict(self.SAFE)
        types["SafeTx"] = "address to"
        e = TypedDataEnvelope("SafeTx", True)
        e.types = {k: self.struct(v) for k, v in types.items()}
        e.types["SafeTx"].members[0].name = fields[len("address ") :]
        self.assertEqual(keccak256(e.encode_type("SafeTx")).get_digest(), ambire_calls._SAFE_TX)
        self.assertIsNone(await_result(ambire_calls.typed_data(e, None)))

    AMBIRE_DOMAIN = "string name,string version,uint256 chainId,address verifyingContract,bytes32 salt"
    TX = "address to,uint256 value,bytes data"

    def user_op(self, calls, call_data, account=ACCOUNT, paymaster=b""):
        types = {
            "EIP712Domain": self.AMBIRE_DOMAIN,
            "Ambire4337AccountOp": "address account,uint256 chainId,uint256 nonce,bytes initCode,bytes32 accountGasLimits,uint256 preVerificationGas,bytes32 gasFees,bytes paymasterAndData,bytes callData,Transaction[] calls,bytes32 hash",
            "Transaction": self.TX,
        }
        gas = (100_000).to_bytes(16, "big") * 2
        fees = (10**9).to_bytes(16, "big") * 2
        return self.decode(
            "Ambire4337AccountOp",
            types,
            [b"Ambire", b"1", w(1), ACCOUNT, w(0)],
            [account, w(1), w(3), b"", gas, w(50_000), fees, paymaster, call_data,
             [[to, w(v), d] for to, v, d in calls], w(9)],
        )

    def test_user_op(self):
        calls = [(USDC, 0, transfer(BOB, 5)), (BOB, 10**18, b"")]
        by_sender = b"\xab\xc5\x34\x5e" + args(("dyn", calls_body(calls)))
        r = self.user_op(calls, by_sender)
        self.assertEqual(
            [p[0] for p in r.review.pages],
            ["Ambire account", "Send", "Send"],
        )
        self.assertEqual(r.review.fee[0][1], "0.00025 ETH")
        r = self.user_op(calls, by_sender, paymaster=ROUTER + b"\x01")
        self.assertEqual(r.review.fee[0], ("Network fee paid by", addr(ROUTER), ambire_calls._HEX))
        # `calls` is for reading only; the account runs callData
        other = [(USDC, 0, transfer(ROUTER, 5)), calls[1]]
        for lie in (other, calls[:1], []):
            with self.assertRaises(ProcessError):
                self.user_op(lie, by_sender)
        with self.assertRaises(ProcessError):
            self.user_op(calls, b"\x00" + by_sender[1:])
        # for another account than the domain's
        with self.assertRaises(ProcessError):
            self.user_op(calls, by_sender, account=BOB)
        # too many to review
        many = [(BOB, 1, b"")] * 301
        with self.assertRaises(ProcessError):
            self.user_op(many, by_sender)
        self.assertFalse((1, 9, 0, 0) in self.host.asked)  # refused by the count

    def test_blind_operation(self):
        types = {"EIP712Domain": self.AMBIRE_DOMAIN, "AmbireOperation": "address account,bytes32 hash"}
        domain = [b"Ambire", b"1", w(1), ACCOUNT, w(0)]
        r = self.decode("AmbireOperation", types, domain, [ACCOUNT, w(7)])
        self.assertEqual(self_titles(r), ["Ambire account", "!"])
        self.assertTrue(r.review.blind)
        with self.assertRaises(ProcessError):
            self.decode("AmbireOperation", types, domain, [BOB, w(7)])
        domain[0] = b"Other"
        with self.assertRaises(ProcessError):
            self.decode("AmbireOperation", types, domain, [ACCOUNT, w(7)])

    def test_message_hash_mismatch(self):
        r = self.decode("SafeTx", self.SAFE, [w(1), ACCOUNT], self.safe_message())
        with self.assertRaises(DataError):
            await_result(r.confirm(b"\x00" * 32))


if __name__ == "__main__":
    unittest.main()
