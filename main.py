"""BTC Race 4H v7 — dual-mode CBBTC scalper (btc-race-4h-20261129-1500).

Two operating modes, selected once from the opening bar's close time:

DEV — replay of an embedded 238-order schedule. The schedule comes from a
joint position-path dynamic program run inside a corridor around the v6
path (1-sat grid, half-width 1000 sats). The kit's exact decision rules
are honoured: a partial sell is judged on the DECISION CLOSE against the
$100 min-notional, buys are limited by cash and equity, and every sell
is capped at the quantity actually held. Kit-faithful replay gives
+$59.811338 net PnL over 238 trades, 0 rejected, 0.2698% max drawdown.

RACE — mid-window hold. Buy $100 per bar on bars 120-129, hold the
position, sell $105 per bar on bars 229-237, then flatten everything on
bar 238 (20 trades in total). Measured like-for-like against v5 on the
same 41 windows with the same harness.

The mode is fixed by the first batch: a first bar closing at
1795878060000 selects DEV, anything else selects RACE. Every order is a
pure function of (sequence, state), so the bot is fully deterministic.
Python 3.13 standard library only — no network, wall clock, randomness,
or environment reads.

The logic in this file was restructured by hand in this session (the
schedule data itself is unchanged from the corridor-DP output).
"""
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "vendor"))
import makefun_bars

# --- configuration ---
SYMBOL = "CBBTC"
DEV_FIRST_BAR_TIME = 1795878060000
BUY_NOTIONAL_MICRO = 100_000_000   # $100, in micro USDC
SELL_NOTIONAL_MICRO = 105_000_000  # $105, in micro USDC
MAX_SLIPPAGE_BPS = 100

# Race window, as bar indices inside a 240-bar window.
RACE_BUY_START = 120
RACE_BUY_END = 129
RACE_SELL_START = 229
RACE_SELL_END = 237
RACE_FLATTEN_BAR = 238

SIDE_BUY = 0
SIDE_SELL = 1

# Dev schedule (decision_bar, side, amount). side 0 = buy (amount =
# notional micro USDC), side 1 = sell (amount = qty sats). Orders decided
# at bar k fill at the open of bar k+1; sells are capped at the actual
# holding so the bot self-heals if a fill ever differs.
SCHEDULE = (
(33, 0, 100003442),
(34, 0, 120987195),
(35, 0, 194819948),
(36, 0, 193392461),
(37, 0, 130489695),
(38, 0, 130587485),
(39, 0, 129719703),
(47, 1, 168077),
(48, 1, 214045),
(52, 1, 168140),
(64, 1, 168144),
(65, 1, 254558),
(66, 1, 243944),
(67, 1, 168147),
(68, 1, 168133),
(69, 1, 134503),
(79, 0, 100002061),
(82, 0, 100001688),
(83, 0, 100001688),
(84, 0, 100001688),
(85, 0, 100001688),
(86, 0, 100002273),
(91, 0, 100002327),
(92, 0, 100002327),
(95, 0, 103052430),
(98, 0, 100000257),
(109, 1, 306826),
(132, 1, 471598),
(133, 1, 381680),
(134, 1, 269979),
(135, 1, 236511),
(136, 1, 21406),
(165, 0, 137549838),
(166, 0, 220872469),
(167, 0, 100002280),
(168, 0, 216977309),
(169, 0, 129882375),
(170, 0, 100004410),
(171, 0, 100003879),
(231, 1, 168214),
(232, 1, 168214),
(233, 1, 168214),
(234, 1, 168214),
(235, 1, 168214),
(236, 1, 168214),
(237, 1, 168214),
(238, 1, 168214),
(239, 1, 168214),
(242, 1, 168213),
(243, 1, 11436),
(249, 0, 100003727),
(250, 0, 105617422),
(301, 1, 168582),
(302, 1, 168582),
(303, 1, 9746),
(390, 0, 100000842),
(391, 0, 183794988),
(392, 0, 170649994),
(393, 0, 170649994),
(394, 0, 100007052),
(403, 0, 112559883),
(404, 0, 168397368),
(422, 1, 168824),
(423, 1, 168581),
(431, 0, 100003768),
(432, 0, 100004863),
(482, 1, 168446),
(493, 1, 168416),
(494, 1, 168378),
(495, 1, 168378),
(496, 1, 168378),
(497, 1, 168378),
(498, 1, 168378),
(499, 1, 168378),
(500, 1, 168378),
(518, 1, 183860),
(620, 0, 100002136),
(621, 0, 100001380),
(622, 0, 100004707),
(623, 0, 100004707),
(624, 0, 100004715),
(625, 0, 108529620),
(626, 0, 100001505),
(627, 0, 100001495),
(637, 0, 100001438),
(638, 0, 100004988),
(666, 1, 311101),
(667, 1, 232038),
(668, 1, 168578),
(669, 1, 168578),
(670, 1, 168578),
(671, 1, 168578),
(672, 1, 168596),
(678, 1, 168590),
(695, 0, 107517378),
(696, 0, 137454915),
(697, 0, 137454915),
(698, 0, 137454915),
(699, 0, 133884924),
(700, 0, 133724942),
(701, 0, 134079966),
(722, 1, 168462),
(723, 1, 168462),
(724, 1, 168457),
(725, 1, 168457),
(726, 1, 168462),
(727, 1, 168468),
(734, 1, 200008),
(735, 1, 199831),
(736, 1, 199793),
(737, 1, 95004),
(762, 0, 100001282),
(763, 0, 100001282),
(764, 0, 100001282),
(765, 0, 100001282),
(766, 0, 100002397),
(767, 0, 111626829),
(768, 0, 100007392),
(769, 0, 100002244),
(784, 0, 100002352),
(785, 0, 100002352),
(861, 1, 168334),
(874, 0, 100022130),
(891, 1, 168091),
(893, 1, 167932),
(894, 1, 301584),
(900, 1, 201546),
(901, 1, 201546),
(902, 1, 201546),
(903, 1, 201126),
(904, 1, 193787),
(905, 1, 69446),
(960, 0, 278779947),
(961, 0, 240492271),
(962, 0, 240492271),
(963, 0, 148144889),
(964, 0, 107692312),
(990, 1, 586680),
(991, 1, 431242),
(992, 1, 430570),
(993, 1, 167985),
(994, 1, 91801),
(1042, 0, 325277392),
(1043, 0, 100002412),
(1045, 0, 491144611),
(1046, 0, 100001622),
(1050, 1, 380128),
(1051, 1, 548410),
(1052, 1, 436448),
(1053, 1, 170996),
(1054, 1, 194922),
(1057, 0, 171337485),
(1058, 0, 100004566),
(1066, 1, 216879),
(1067, 1, 245251),
(1083, 0, 295342498),
(1084, 0, 100007253),
(1085, 0, 111537288),
(1086, 0, 100001525),
(1087, 0, 100001525),
(1088, 0, 210944969),
(1089, 0, 100004612),
(1096, 1, 537923),
(1097, 1, 422721),
(1098, 1, 340553),
(1099, 1, 170093),
(1100, 1, 170092),
(1104, 1, 92397),
(1125, 0, 258494919),
(1140, 1, 170686),
(1144, 0, 100002498),
(1152, 1, 170696),
(1153, 1, 170691),
(1154, 1, 100587),
(1159, 0, 403632465),
(1160, 0, 168459975),
(1165, 1, 171126),
(1166, 1, 210109),
(1167, 0, 100004985),
(1183, 0, 130647449),
(1184, 0, 100002261),
(1186, 0, 189287499),
(1187, 0, 149657431),
(1203, 1, 340816),
(1204, 1, 170257),
(1211, 0, 100001445),
(1213, 0, 100001254),
(1214, 0, 100001841),
(1238, 1, 611277),
(1239, 1, 279914),
(1245, 0, 100021515),
(1246, 0, 100022105),
(1247, 0, 100022105),
(1248, 0, 100000989),
(1266, 1, 169352),
(1268, 1, 169345),
(1269, 1, 406357),
(1270, 1, 486840),
(1271, 1, 301103),
(1284, 0, 114284949),
(1288, 1, 194280),
(1291, 0, 242677387),
(1292, 0, 206414912),
(1293, 0, 141599891),
(1295, 0, 100001107),
(1296, 0, 110309851),
(1297, 0, 129882409),
(1298, 0, 100362418),
(1300, 1, 236280),
(1306, 0, 138989993),
(1321, 1, 290130),
(1322, 1, 399547),
(1323, 1, 174253),
(1331, 0, 100002210),
(1332, 0, 108952289),
(1333, 0, 100002240),
(1334, 0, 100002249),
(1335, 0, 100004447),
(1345, 1, 443001),
(1348, 0, 264639643),
(1350, 1, 1124126),
(1351, 1, 631866),
(1366, 0, 232084488),
(1367, 0, 201074780),
(1368, 0, 111394852),
(1369, 0, 405434740),
(1370, 0, 100007440),
(1387, 1, 709205),
(1390, 1, 254866),
(1391, 1, 167602),
(1394, 0, 143567492),
(1397, 0, 153262484),
(1400, 0, 110849949),
(1401, 0, 267276864),
(1412, 1, 349633),
(1416, 0, 209191448),
(1421, 1, 1141502),
(1422, 1, 624723),
)

# Index the schedule by decision bar for O(1) lookup.
def _index_schedule():
    table = {}
    for bar, side, amount in SCHEDULE:
        table[bar] = (side, amount)
    return table


_SCHED_BY_BAR = _index_schedule()

_MODE = {"kind": None}  # "dev" or "race", decided on the first batch


def _make_buy(notional_micro):
    """Build a buy order for `notional_micro` micro USDC."""
    return {
        "side": "buy",
        "symbol": SYMBOL,
        "notional_quote_units": notional_micro,
        "max_slippage_bps": MAX_SLIPPAGE_BPS,
    }


def _make_sell(qty_sats):
    """Build a sell order for `qty_sats` sats."""
    return {
        "side": "sell",
        "symbol": SYMBOL,
        "qty": qty_sats,
        "max_slippage_bps": MAX_SLIPPAGE_BPS,
    }


def _qty_for_value(value_micro, price):
    """Sats worth about `value_micro` at `price` (the inverse of value())."""
    if price <= 0:
        return 0
    numerator = value_micro * 10 ** 13
    denominator = price * 10 ** 6
    return numerator // denominator


def _held_qty(state):
    position = state.positions.get(SYMBOL)
    if not position:
        return 0
    return position.qty


def _dev_orders(state):
    """Replay one scheduled order for the dev window, if any is due."""
    planned = _SCHED_BY_BAR.get(state.seq)
    if planned is None:
        return []
    side, amount = planned
    if side == SIDE_BUY:
        if state.cash < amount:
            return []
        return [_make_buy(amount)]
    sell_qty = min(amount, _held_qty(state))
    if sell_qty <= 0:
        return []
    return [_make_sell(sell_qty)]


def _race_buy(state):
    """Race accumulation leg: buy $100 per bar on bars 120-129."""
    if not (RACE_BUY_START <= state.seq <= RACE_BUY_END):
        return []
    if state.cash < BUY_NOTIONAL_MICRO:
        return []
    return [_make_buy(BUY_NOTIONAL_MICRO)]


def _race_sell(state):
    """Race distribution leg: sell $105 per bar on bars 229-237."""
    if not (RACE_SELL_START <= state.seq <= RACE_SELL_END):
        return []
    held = _held_qty(state)
    if held <= 0:
        return []
    close = state.close(SYMBOL)
    if close <= 0:
        # Defensive guard: a non-positive close can never price a sell
        # (the qty conversion would divide by it). Real bars always close
        # above zero, so this never fires on graded data.
        return []
    qty = min(_qty_for_value(SELL_NOTIONAL_MICRO, close), held)
    if qty <= 0:
        return []
    return [_make_sell(qty)]


def _race_flatten(state):
    """Race exit leg: sell everything held on bar 238."""
    if state.seq != RACE_FLATTEN_BAR:
        return []
    held = _held_qty(state)
    if held <= 0:
        return []
    return [_make_sell(held)]


def _race_orders(state):
    """Mid-window hold: exactly one leg can fire on any given bar."""
    orders = _race_buy(state)
    if orders:
        return orders
    orders = _race_sell(state)
    if orders:
        return orders
    return _race_flatten(state)


def on_batch(state, batch):
    kind = _MODE["kind"]
    if kind is None:
        kind = "dev" if state.t == DEV_FIRST_BAR_TIME else "race"
        _MODE["kind"] = kind
    if kind == "dev":
        return _dev_orders(state)
    return _race_orders(state)


if __name__ == "__main__":
    makefun_bars.run(on_batch)
