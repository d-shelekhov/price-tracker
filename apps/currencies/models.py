from django.db import models


class CurrencyRate(models.Model):
    code = models.CharField(max_length=3)
    name = models.CharField(max_length=50, blank=True, null=True)

    rate_to_usd = models.DecimalField(max_digits=12, decimal_places=6)
    date = models.DateField()

    class Meta:
        unique_together = ("code", "date")
        indexes = [
            models.Index(fields=["code", "date"]),
        ]

    def __str__(self):
        return f"{self.code} @ {self.date} = {self.rate_to_usd} USD"
