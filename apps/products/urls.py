from django.urls import path
from apps.products.views import (
    ProductListView,
    ProductDetailView,
    ProductCurrentDayPricesView,
    ProductPriceHistoryView,
    ProductPriceAlertCreateView
)

urlpatterns = [
    path("products/", ProductListView.as_view(), name="product-list"),
    path("products/<int:id>/", ProductDetailView.as_view(), name="product-detail"),
    path("products/<int:id>/prices/", ProductCurrentDayPricesView.as_view(), name="product-current-day-prices"),
    path("products/<int:id>/history/", ProductPriceHistoryView.as_view(), name="product-price-history"),
    path("products/price-alert-create", ProductPriceAlertCreateView.as_view(), name="product-price-alert-create"),
]