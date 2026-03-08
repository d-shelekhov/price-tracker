from django.db import models
from apps.products.models import StoreProduct, Product


class PriceSnapshot(models.Model):
    store_product = models.ForeignKey(StoreProduct, on_delete=models.CASCADE, related_name="prices")
    price_usd = models.DecimalField(max_digits=10, decimal_places=2)
    collected_at = models.DateTimeField()

    class Meta:
        indexes = [
            models.Index(fields=["store_product", "collected_at"]),
        ]

class ProductDailyStats(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="daily_stats")
    date = models.DateField()
    min_price_usd = models.DecimalField(max_digits=10, decimal_places=2)
    max_price_usd = models.DecimalField(max_digits=10, decimal_places=2)
    avg_price_usd = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        unique_together = ("product", "date")
        indexes = [
            models.Index(fields=["product", "date"]),
        ]
