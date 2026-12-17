import asyncio
import contextlib
from collections.abc import AsyncIterator, Iterator
from contextlib import asynccontextmanager
from datetime import datetime
from decimal import Decimal
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker

from app.config import Settings, get_settings
from app.db import OrderRow, make_engine, make_session_factory, session_scope
from app.domain import Fill, Position, Side, compute_positions, fill_price
from app.observability import ORDERS, configure_logging, install_metrics
from app.prices import FeedPriceProvider, PriceProvider


class OrderIn(BaseModel):
    symbol: str = Field(min_length=1, max_length=20)
    side: Side
    quantity: Decimal = Field(gt=0, max_digits=18, decimal_places=8)


class OrderOut(BaseModel):
    id: int
    symbol: str
    side: Side
    quantity: Decimal
    fill_price: Decimal
    created_at: datetime


class PositionOut(BaseModel):
    symbol: str
    net_quantity: Decimal
    average_price: Decimal
    realized_pnl: Decimal
    unrealized_pnl: Decimal
    margin: Decimal


class PositionsOut(BaseModel):
    positions: list[PositionOut]
    total_realized_pnl: Decimal
    total_unrealized_pnl: Decimal
    total_margin: Decimal


def _to_out(p: Position) -> PositionOut:
    return PositionOut(
        symbol=p.symbol,
        net_quantity=p.net_quantity,
        average_price=p.average_price,
        realized_pnl=p.realized_pnl,
        unrealized_pnl=p.unrealized_pnl,
        margin=p.margin,
    )


def create_app(
    settings: Settings | None = None,
    provider: PriceProvider | None = None,
    engine: Engine | None = None,
) -> FastAPI:
    settings = settings or get_settings()
    configure_logging(settings.log_level)
    engine = engine or make_engine(settings.database_url)
    factory: sessionmaker[Session] = make_session_factory(engine)
    feed: FeedPriceProvider | None = None
    if provider is None and settings.pricing_feed_url:
        feed = FeedPriceProvider(settings.pricing_feed_url)
        provider = feed

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        task = asyncio.create_task(feed.run()) if feed else None
        try:
            yield
        finally:
            if task:
                task.cancel()
                with contextlib.suppress(asyncio.CancelledError):
                    await task

    app = FastAPI(title="order-api", version="0.1.0", lifespan=lifespan)
    install_metrics(app)

    def get_session() -> Iterator[Session]:
        yield from session_scope(factory)

    SessionDep = Annotated[Session, Depends(get_session)]

    @app.get("/healthz")
    def healthz() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/readyz")
    def readyz(session: SessionDep) -> dict[str, str]:
        try:
            session.execute(text("SELECT 1"))
        except SQLAlchemyError as exc:
            raise HTTPException(status_code=503, detail="database unavailable") from exc
        return {"status": "ready"}

    @app.post("/orders", response_model=OrderOut, status_code=201)
    def create_order(order: OrderIn, session: SessionDep) -> OrderRow:
        quote = provider.get_quote(order.symbol) if provider else None
        if quote is None:
            raise HTTPException(
                status_code=503, detail=f"Aucun prix disponible pour {order.symbol}"
            )
        row = OrderRow(
            symbol=order.symbol,
            side=order.side.value,
            quantity=order.quantity,
            fill_price=fill_price(quote, order.side),
        )
        session.add(row)
        session.commit()
        ORDERS.labels(order.symbol, order.side.value).inc()
        return row

    @app.get("/orders", response_model=list[OrderOut])
    def list_orders(session: SessionDep) -> list[OrderRow]:
        return list(session.scalars(select(OrderRow).order_by(OrderRow.id)))

    @app.get("/positions", response_model=PositionsOut)
    def get_positions(session: SessionDep) -> PositionsOut:
        rows = session.scalars(select(OrderRow).order_by(OrderRow.id))
        fills = [Fill(r.symbol, Side(r.side), r.quantity, r.fill_price) for r in rows]
        quotes = provider.all_quotes() if provider else {}
        positions = compute_positions(fills, quotes, settings.margin_rate)
        return PositionsOut(
            positions=[_to_out(p) for p in positions],
            total_realized_pnl=sum((p.realized_pnl for p in positions), Decimal(0)),
            total_unrealized_pnl=sum((p.unrealized_pnl for p in positions), Decimal(0)),
            total_margin=sum((p.margin for p in positions), Decimal(0)),
        )

    return app


app = create_app()
