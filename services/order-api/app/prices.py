"""Fournisseur de cotations alimenté par le flux SSE de pricing-feed."""

import asyncio
import json
import logging
from decimal import Decimal
from typing import Protocol

import httpx

from app.domain import Quote
from app.observability import FEED_UP

log = logging.getLogger(__name__)

PRICE_SCALE = Decimal(100000)


class PriceProvider(Protocol):
    def get_quote(self, symbol: str) -> Quote | None: ...

    def all_quotes(self) -> dict[str, Quote]: ...


def parse_tick(payload: str) -> Quote:
    """Convertit un tick JSON du pricing-feed (prix entiers, échelle 1e5) en cotation."""
    data = json.loads(payload)
    return Quote(
        symbol=str(data["symbol"]),
        bid=Decimal(int(data["bid"])) / PRICE_SCALE,
        ask=Decimal(int(data["ask"])) / PRICE_SCALE,
    )


class FeedPriceProvider:
    def __init__(self, stream_url: str) -> None:
        self._url = stream_url
        self._quotes: dict[str, Quote] = {}

    def get_quote(self, symbol: str) -> Quote | None:
        return self._quotes.get(symbol)

    def all_quotes(self) -> dict[str, Quote]:
        return dict(self._quotes)

    async def run(self) -> None:
        """Consomme le flux en boucle, avec reconnexion."""
        while True:
            try:
                async with (
                    httpx.AsyncClient(timeout=httpx.Timeout(5.0, read=None)) as client,
                    client.stream("GET", self._url) as resp,
                ):
                    resp.raise_for_status()
                    FEED_UP.set(1)
                    async for line in resp.aiter_lines():
                        if line.startswith("data: "):
                            quote = parse_tick(line.removeprefix("data: "))
                            self._quotes[quote.symbol] = quote
            except asyncio.CancelledError:
                raise
            except Exception:
                FEED_UP.set(0)
                log.warning("flux de prix indisponible, nouvelle tentative", exc_info=True)
                await asyncio.sleep(2)
