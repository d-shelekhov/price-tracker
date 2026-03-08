from datetime import datetime, date
from decimal import Decimal
from asgiref.sync import sync_to_async

from apps.currencies.integrations import NBUClient
from apps.currencies.models import CurrencyRate
from config.constants import CurrencyChoices


class CurrencyManager:
    base_currency = CurrencyChoices.USD

    def __init__(self):
        self.client = NBUClient()
        self.target_currencies = [CurrencyChoices.UAH, CurrencyChoices.EUR, CurrencyChoices.PLN, CurrencyChoices.UAH]

    async def update_rates(self):
        data = await self.client.get_rates(currencies=self.target_currencies)
        usd_entry = next(x for x in data if x["cc"] == CurrencyChoices.USD)
        usd_to_uah = Decimal(usd_entry["rate"])
        converted_date = datetime.strptime(usd_entry["exchangedate"], "%d.%m.%Y").date()

        for entry in data:
            code = entry["cc"]
            name = entry["txt"]

            match code:
                case CurrencyChoices.USD:
                    rate_to_usd = Decimal(1)
                case CurrencyChoices.UAH:
                    rate_to_usd = Decimal(1) / usd_to_uah
                case _:
                    rate_to_usd = Decimal(entry["rate"]) / usd_to_uah

            await sync_to_async(CurrencyRate.objects.update_or_create)(
                code=code,
                date=converted_date,
                defaults={"name": name, "rate_to_usd": rate_to_usd},
            )

    def convert(self, amount: Decimal, from_currency: str, to_currency: str, on_date: date = None) -> Decimal | None:
        if from_currency == to_currency:
            return amount

        if on_date is None:
            on_date = date.today()

        from_rate = CurrencyRate.objects.filter(code=from_currency, date=on_date).first()
        if not from_rate:
            return None
        to_rate = CurrencyRate.objects.filter(code=to_currency, date=on_date).first()
        if not to_rate:
            return None

        usd_amount = amount / from_rate.rate_to_usd
        return usd_amount * to_rate.rate_to_usd
