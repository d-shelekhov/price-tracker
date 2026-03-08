import httpx


class NBUClient:

    BASE_URL = "https://bank.gov.ua/NBUStatService/v1/statdirectory/exchange"

    async def get_rates(self, currencies: list, date: int=None):
        params = {"valcode": ",".join(currencies)}

        if date:
            params["date"] = str(date)

        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.BASE_URL}&json", params=params)
            response.raise_for_status()
        return response.json()
