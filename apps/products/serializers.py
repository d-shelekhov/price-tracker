from rest_framework import serializers

from apps.currencies.utils import CurrencyManager
from apps.prices.models import PriceSnapshot
from apps.products.models import Product, PriceAlert
from config.constants import CurrencyChoices


class ProductListSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    min_price = serializers.SerializerMethodField()
    max_price = serializers.SerializerMethodField()
    trend = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = ['id', 'name', 'min_price', 'max_price', 'trend']

    def get_min_price(self, obj) -> float | None:
        currency = self.context.get("currency", CurrencyChoices.USD)
        currency_manager = CurrencyManager()
        converted_value = currency_manager.convert(obj.min_price_usd, CurrencyChoices.USD, currency)
        return converted_value

    def get_max_price(self, obj) -> float | None:
        currency = self.context.get("currency", CurrencyChoices.USD)
        currency_manager = CurrencyManager()
        converted_value = currency_manager.convert(obj.max_price_usd, CurrencyChoices.USD, currency)
        return converted_value

    def get_trend(self, obj) -> float | None:
        min_price = getattr(obj, "min_price_usd", None)
        avg_30d = getattr(obj, "avg_30d_usd", None)
        if min_price is None or avg_30d is None:
            return None
        if min_price > avg_30d:
            return "up"
        elif min_price < avg_30d:
            return "down"
        return "same"


class ProductDetailSerializer(serializers.ModelSerializer):
    min_price = serializers.SerializerMethodField()
    max_price = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = ['id', 'name', 'description', 'min_price', 'max_price']

    def get_min_price(self, obj) -> float | None:
        currency = self.context.get("currency", CurrencyChoices.USD)
        currency_manager = CurrencyManager()
        converted_value = currency_manager.convert(obj.min_price_usd, CurrencyChoices.USD, currency)
        return converted_value

    def get_max_price(self, obj) -> float | None:
        currency = self.context.get("currency", CurrencyChoices.USD)
        currency_manager = CurrencyManager()
        converted_value = currency_manager.convert(obj.max_price_usd, CurrencyChoices.USD, currency)
        return converted_value


class ProductCurrentDayPricesSerializer(serializers.ModelSerializer):
    store_name = serializers.CharField(source="store_product.store_name")
    price = serializers.SerializerMethodField()

    class Meta:
        model = PriceSnapshot
        fields = ["store_name", "price"]

    def get_price(self, obj) -> float | None:
        currency = self.context.get("currency", CurrencyChoices.USD)
        currency_manager = CurrencyManager()
        converted_value = currency_manager.convert(obj.price_usd, CurrencyChoices.USD, currency)
        return converted_value


class ProductDailyPriceSerializer(serializers.Serializer):
    class StorePricePointSerializer(serializers.Serializer):
        store_name = serializers.CharField()
        price = serializers.FloatField()

    date = serializers.DateField()
    avg_price = serializers.FloatField()
    store_prices = StorePricePointSerializer(many=True)


class PriceAlertSerializer(serializers.ModelSerializer):
    class Meta:
        model = PriceAlert
        fields = ["product_id", "target_price"]

    def validate_target_price(self, value):
        if value <= 0:
            raise serializers.ValidationError("Target price must be greater than zero")
        return value
