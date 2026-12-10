from decimal import Decimal

from sqlalchemy import delete, desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.price import Price


class PriceRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, ticker: str, price: Decimal, timestamp: int) -> Price:
        price_obj = Price(
            ticker=ticker,
            price=price,
            timestamp=timestamp,
        )
        self.session.add(price_obj)
        # Отправляем запись в БД, чтобы она получила id перед подсчетом
        await self.session.flush()

        # Находим id 100-й с конца записи во всей таблице
        subquery = (
            select(Price.id)
            .order_by(desc(Price.id))
            .offset(99)
            .limit(1)
            .scalar_subquery()
        )
        # Удаляем всё, что было добавлено раньше этой 100-й записи
        await self.session.execute(delete(Price).where(Price.id < subquery))
        await self.session.commit()
        await self.session.refresh(price_obj)
        return price_obj

    async def get_all_by_ticker(self, ticker: str) -> list[Price]:
        result = await self.session.execute(
            select(Price).where(Price.ticker == ticker).order_by(Price.timestamp.asc())
        )
        return list(result.scalars().all())

    async def get_latest_by_ticker(self, ticker: str) -> Price | None:
        result = await self.session.execute(
            select(Price)
            .where(Price.ticker == ticker)
            .order_by(desc(Price.timestamp))
            .limit(1)
        )
        return result.scalar_one_or_none()

    async def get_by_ticker_and_date_range(
        self, ticker: str, timestamp_from: int, timestamp_to: int
    ) -> list[Price]:

        result = await self.session.execute(
            select(Price)
            .where(
                Price.ticker == ticker,
                Price.timestamp >= timestamp_from,
                Price.timestamp <= timestamp_to,
            )
            .order_by(Price.timestamp.asc())
        )
        return list(result.scalars().all())
