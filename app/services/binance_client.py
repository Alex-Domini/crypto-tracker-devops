import httpx
from decimal import Decimal


class BinanceClient:
    BASE_URL = "https://api.binance.com/api/v3/ticker/price"

    def __init__(self, client: httpx.AsyncClient) -> None:
        self.client = client

    async def get_index_price(self, index_name: str) -> Decimal:
        symbol = index_name.upper()

        params = {"symbol": symbol}
        response = await self.client.get(
            self.BASE_URL,
            params=params,
        )
        response.raise_for_status()
        data = response.json()

        price = data.get("price")
        if price is None:
            raise ValueError("Binance response does not contain 'price'")
        return Decimal(str(price))
