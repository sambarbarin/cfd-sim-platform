"""Logique financière pure : exécution, netting, P&L et marge (Decimal uniquement)."""

from collections.abc import Iterable
from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum


class Side(StrEnum):
    BUY = "BUY"
    SELL = "SELL"


@dataclass(frozen=True)
class Quote:
    symbol: str
    bid: Decimal
    ask: Decimal


@dataclass(frozen=True)
class Fill:
    symbol: str
    side: Side
    quantity: Decimal
    price: Decimal


@dataclass(frozen=True)
class Position:
    symbol: str
    net_quantity: Decimal
    average_price: Decimal
    realized_pnl: Decimal
    unrealized_pnl: Decimal
    margin: Decimal


def fill_price(quote: Quote, side: Side) -> Decimal:
    """Un achat est exécuté à l'ask, une vente au bid."""
    return quote.ask if side is Side.BUY else quote.bid


@dataclass
class _State:
    net: Decimal = Decimal(0)
    avg: Decimal = Decimal(0)
    realized: Decimal = Decimal(0)


def _apply(state: _State, fill: Fill) -> None:
    signed = fill.quantity if fill.side is Side.BUY else -fill.quantity

    if state.net == 0 or (state.net > 0) == (signed > 0):
        total = abs(state.net) + fill.quantity
        state.avg = (abs(state.net) * state.avg + fill.quantity * fill.price) / total
        state.net += signed
        return

    closing = min(fill.quantity, abs(state.net))
    direction = Decimal(1) if state.net > 0 else Decimal(-1)
    state.realized += closing * (fill.price - state.avg) * direction
    state.net += signed
    if state.net == 0:
        state.avg = Decimal(0)
    elif (state.net > 0) == (signed > 0):
        # la position s'est retournée : le reliquat s'ouvre au prix d'exécution
        state.avg = fill.price


def compute_positions(
    fills: Iterable[Fill],
    quotes: dict[str, Quote],
    margin_rate: Decimal,
) -> list[Position]:
    """Calcule les positions nettes à partir des exécutions, dans l'ordre chronologique.

    Le P&L latent est valorisé au prix de sortie (bid pour un long, ask pour un short).
    La marge vaut |quantité nette| * prix de valorisation * taux de marge.
    Sans cotation disponible, P&L latent et marge valent 0.
    """
    states: dict[str, _State] = {}
    for fill in fills:
        _apply(states.setdefault(fill.symbol, _State()), fill)

    positions: list[Position] = []
    for symbol, st in sorted(states.items()):
        quote = quotes.get(symbol)
        unrealized = Decimal(0)
        margin = Decimal(0)
        if quote is not None and st.net != 0:
            mark = quote.bid if st.net > 0 else quote.ask
            unrealized = st.net * (mark - st.avg)
            margin = abs(st.net) * mark * margin_rate
        positions.append(
            Position(
                symbol=symbol,
                net_quantity=st.net,
                average_price=st.avg,
                realized_pnl=st.realized,
                unrealized_pnl=unrealized,
                margin=margin,
            )
        )
    return positions
