from collections.abc import Iterator
from decimal import Decimal as D

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool

from app.config import Settings
from app.db import Base
from app.domain import Quote
from app.main import create_app


class FakeProvider:
    def __init__(self) -> None:
        self.quotes = {"EURUSD": Quote("EURUSD", bid=D("1.0795"), ask=D("1.0805"))}

    def get_quote(self, symbol: str) -> Quote | None:
        return self.quotes.get(symbol)

    def all_quotes(self) -> dict[str, Quote]:
        return dict(self.quotes)


@pytest.fixture
def client() -> Iterator[TestClient]:
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    app = create_app(Settings(database_url="sqlite://"), provider=FakeProvider(), engine=engine)
    with TestClient(app) as c:
        yield c
