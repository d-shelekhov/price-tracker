from django.db.models import TextChoices


class CurrencyChoices(TextChoices):
    USD = 'usd'
    EUR = 'eur'
    PLN = 'pln'
    UAH = 'uah'
