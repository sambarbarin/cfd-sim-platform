from decimal import Decimal as D

from app.domain import Fill, Quote, Side, compute_positions, fill_price

RATE = D("0.05")
Q = {"EURUSD": Quote("EURUSD", bid=D("1.0795"), ask=D("1.0805"))}


def test_fill_price_buy_at_ask_sell_at_bid() -> None:
    assert fill_price(Q["EURUSD"], Side.BUY) == D("1.0805")
    assert fill_price(Q["EURUSD"], Side.SELL) == D("1.0795")


def test_long_position_pnl_and_margin() -> None:
    fills = [Fill("EURUSD", Side.BUY, D(100), D("1.0000"))]
    (pos,) = compute_positions(fills, Q, RATE)
    assert pos.net_quantity == D(100)
    assert pos.average_price == D("1.0000")
    assert pos.unrealized_pnl == D(100) * (D("1.0795") - D("1.0000"))
    assert pos.margin == D(100) * D("1.0795") * RATE


def test_short_position_valued_at_ask() -> None:
    fills = [Fill("EURUSD", Side.SELL, D(10), D("1.1000"))]
    (pos,) = compute_positions(fills, Q, RATE)
    assert pos.net_quantity == D(-10)
    assert pos.unrealized_pnl == D(-10) * (D("1.0805") - D("1.1000"))


def test_average_price_is_weighted() -> None:
    fills = [
        Fill("EURUSD", Side.BUY, D(10), D("1.00")),
        Fill("EURUSD", Side.BUY, D(30), D("2.00")),
    ]
    (pos,) = compute_positions(fills, {}, RATE)
    assert pos.average_price == D("1.75")


def test_partial_close_realizes_pnl() -> None:
    fills = [
        Fill("EURUSD", Side.BUY, D(10), D("1.00")),
        Fill("EURUSD", Side.SELL, D(4), D("1.50")),
    ]
    (pos,) = compute_positions(fills, {}, RATE)
    assert pos.net_quantity == D(6)
    assert pos.average_price == D("1.00")
    assert pos.realized_pnl == D("2.00")


def test_full_close_resets_average() -> None:
    fills = [
        Fill("EURUSD", Side.SELL, D(5), D("2.00")),
        Fill("EURUSD", Side.BUY, D(5), D("1.00")),
    ]
    (pos,) = compute_positions(fills, Q, RATE)
    assert pos.net_quantity == 0
    assert pos.average_price == 0
    assert pos.realized_pnl == D("5.00")
    assert pos.margin == 0


def test_flip_position_opens_remainder_at_fill_price() -> None:
    fills = [
        Fill("EURUSD", Side.BUY, D(10), D("1.00")),
        Fill("EURUSD", Side.SELL, D(15), D("1.20")),
    ]
    (pos,) = compute_positions(fills, {}, RATE)
    assert pos.net_quantity == D(-5)
    assert pos.average_price == D("1.20")
    assert pos.realized_pnl == D("2.00")


def test_decimal_precision_is_exact() -> None:
    fills = [
        Fill("EURUSD", Side.BUY, D("0.1"), D("0.1")),
        Fill("EURUSD", Side.BUY, D("0.2"), D("0.2")),
    ]
    (pos,) = compute_positions(fills, {}, RATE)
    assert pos.net_quantity == D("0.3")
