from django.shortcuts import get_object_or_404
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework import generics
from django.db.models import OuterRef, Subquery, Avg
from datetime import timedelta
from django.utils.timezone import now
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from apps.currencies.utils import CurrencyManager
from apps.products.filters import ProductFilter
from apps.products.models import Product, UserTrackedProduct
from apps.prices.models import ProductDailyStats, PriceSnapshot
from apps.products.serializers import (
    ProductListSerializer,
    ProductDetailSerializer,
    ProductCurrentDayPricesSerializer,
    ProductDailyPriceSerializer,
    PriceAlertSerializer
)
from config.constants import CurrencyChoices


@extend_schema(
    parameters=[
        OpenApiParameter(
            name="currency",
            description="Currency code",
            required=True,
            type=OpenApiTypes.STR,
            enum=["USD", "EUR", "PLN", "UAH"],
        ),
    ]
)
class ProductListView(generics.ListAPIView):
    serializer_class = ProductListSerializer
    filterset_class = ProductFilter

    def get_queryset(self):
        today = now().date()
        thirty_days_ago = today - timedelta(days=30)
        tracked_product_ids = UserTrackedProduct.objects\
            .filter(user_id=self.request.user.id)\
            .values_list("product_id", flat=True)

        today_stats = ProductDailyStats.objects.filter(product=OuterRef('pk'), date=today)
        avg_30d_stats = ProductDailyStats.objects.filter(
            product=OuterRef('pk'),
            date__gte=thirty_days_ago,
            date__lt=today
        ).values('product').annotate(avg_price=Avg('avg_price_usd')).values('avg_price')

        queryset = Product.objects.filter(id__in=tracked_product_ids).annotate(
            min_price_usd=Subquery(today_stats.values('min_price_usd')[:1]),
            max_price_usd=Subquery(today_stats.values('max_price_usd')[:1]),
            avg_30d_usd=Subquery(avg_30d_stats[:1]),
        )
        return queryset

    def get_serializer_context(self):
        currency = self.request.query_params.get("currency")
        if not currency:
            raise ValidationError("currency query param is required")
        return {"currency": currency.upper()}


@extend_schema(
    parameters=[
        OpenApiParameter(
            name="currency",
            description="Currency code",
            required=True,
            type=OpenApiTypes.STR,
            enum=["USD", "EUR", "PLN", "UAH"],
        ),
    ]
)
class ProductDetailView(generics.RetrieveAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductDetailSerializer
    lookup_field = "id"

    def get_queryset(self):
        today = now().date()

        tracked_product_ids = UserTrackedProduct.objects\
            .filter(user_id=self.request.user.id)\
            .values_list("product_id", flat=True)

        today_stats = ProductDailyStats.objects.filter(product=OuterRef('pk'), date=today)

        queryset = Product.objects.filter(id__in=tracked_product_ids).annotate(
            min_price_usd=Subquery(today_stats.values('min_price_usd')[:1]),
            max_price_usd=Subquery(today_stats.values('max_price_usd')[:1]),
        )
        return queryset

    def get_serializer_context(self):
        currency = self.request.query_params.get("currency")
        if not currency:
            raise ValidationError("currency query param is required")
        return {"currency": currency.upper()}


@extend_schema(
    parameters=[
        OpenApiParameter(
            name="currency",
            description="Currency code",
            required=True,
            type=OpenApiTypes.STR,
            enum=["USD", "EUR", "PLN", "UAH"],
        ),
    ]
)
class ProductCurrentDayPricesView(generics.ListAPIView):
    serializer_class = ProductCurrentDayPricesSerializer
    queryset = Product.objects.all()

    def get_queryset(self):
        product_id = self.kwargs.get("id")
        if not product_id:
            raise ValidationError("product id is required")

        tracked_product_ids = UserTrackedProduct.objects\
            .filter(user_id=self.request.user.id)\
            .values_list("product_id", flat=True)

        queryset = PriceSnapshot.objects\
            .filter(
                id__in=tracked_product_ids,
                store_product__product_id=product_id,
                collected_at__date=now().date()
            )\
            .select_related("store_product")
        return queryset

    def get_serializer_context(self):
        currency = self.request.query_params.get("currency")
        if not currency:
            raise ValidationError("currency query param is required")
        return {"currency": currency.upper()}


class ProductPriceHistoryView(generics.RetrieveAPIView):
    serializer_class = ProductDailyPriceSerializer
    lookup_url_kwarg = "id"

    @extend_schema(
        parameters=[
            OpenApiParameter(
                name="currency",
                description="Currency code",
                required=True,
                type=OpenApiTypes.STR,
                enum=["USD", "EUR", "PLN", "UAH"],
            ),
        ],
        responses=ProductDailyPriceSerializer(many=True)
    )
    def get(self, request, *args, **kwargs):
        currency = request.query_params.get("currency")
        if not currency:
            raise ValidationError("query param is required")
        currency = currency.upper()
        currency_manager = CurrencyManager()

        product = get_object_or_404(Product, pk=kwargs["id"])
        snapshots = PriceSnapshot.objects.filter(store_product__product=product).order_by("collected_at")

        snapshots_by_date = {}
        for snapshot in snapshots:
            snap_date = snapshot.collected_at.date()
            snapshots_by_date.setdefault(snap_date, []).append(snapshot)

        history = []
        for snapshot_date, snapshots_list in snapshots_by_date.items():
            store_prices = []
            total = 0
            for snapshot in snapshots_list:
                price = currency_manager.convert(snapshot.price_usd, CurrencyChoices.USD, currency)
                store_prices.append({"store_name": snapshot.store_product.store_name, "price": price})
                total += price

            avg_price = total / len(store_prices) if store_prices else 0
            history.append({"date": snapshot_date, "avg_price": avg_price, "store_prices": store_prices})

        serializer = self.get_serializer(history, many=True)
        return Response(serializer.data)


class ProductPriceAlertCreateView(generics.CreateAPIView):
    serializer_class = PriceAlertSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
