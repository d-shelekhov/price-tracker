from django.contrib.auth import get_user_model
from django.db import models

from apps.products.constants import StoreNameChoices


class Product(models.Model):
    name = models.CharField(max_length=512)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class UserTrackedProduct(models.Model):
    user = models.ForeignKey(get_user_model(), on_delete=models.CASCADE, related_name="tracked_products")
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "product")


class StoreProduct(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="store_products")
    store_name = models.CharField(choices=StoreNameChoices)
    external_id = models.CharField(max_length=128)

    class Meta:
        unique_together = ("store_name", "external_id")


class PriceAlert(models.Model):
    user = models.ForeignKey(get_user_model(), on_delete=models.CASCADE, related_name="price_alerts")
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    target_price = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    is_sent = models.BooleanField(default=False)
