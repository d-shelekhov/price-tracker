import asyncio

from asgiref.sync import sync_to_async
from django.db import models
from django.utils.timezone import now

from apps.prices.integrations import StoreFactory
from apps.prices.models import PriceSnapshot, ProductDailyStats
from apps.products.models import StoreProduct


class PriceManager:
    def __init__(self):
        self.store_adapters = {
            store_adapter.store_name: store_adapter for store_adapter in StoreFactory.get_stores()
        }

    async def process_prices(self):
        store_products = await sync_to_async(self._get_store_products)()

        tasks = []
        for store_product in store_products:
            store_adapter = self.store_adapters.get(store_product.store_name)
            if not store_adapter:
                continue
            tasks.append(self._get_price(store_adapter, store_product.external_id))

        prices = await asyncio.gather(*tasks)

        snapshots_batch = [
            PriceSnapshot(
                store_product=store_product,
                price_usd=price,
                collected_at=now()
            ) for store_product, price in prices
        ]
        await sync_to_async(PriceSnapshot.objects.bulk_create)(snapshots_batch)
        await self.process_daily_stats()

    async def process_daily_stats(self):
        await sync_to_async(self._calculate_daily_stats)()

    def _get_store_products(self):
        return list(StoreProduct.objects.select_related("product"))

    async def _get_price(self, adapter, store_product):
        price = await adapter.get_price(store_product.external_id)
        return store_product, price

    def _calculate_daily_stats(self):
        price_snapshots = PriceSnapshot.objects\
            .filter(collected_at__date=now().date())\
            .values("store_product__product")\
            .annotate(
                min_price=models.Min("price_usd"),
                max_price=models.Max("price_usd"),
                avg_price=models.Avg("price_usd"),
            )

        for price_snapshot in price_snapshots:
            ProductDailyStats.objects.update_or_create(
                product_id=price_snapshot["store_product__product"],
                date=now().date(),
                defaults={
                    "min_price_usd": price_snapshot["min_price"],
                    "max_price_usd": price_snapshot["max_price"],
                    "avg_price_usd": price_snapshot["avg_price"],
                },
            )
