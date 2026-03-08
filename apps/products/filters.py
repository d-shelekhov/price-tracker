import django_filters
from apps.products.models import Product

class ProductFilter(django_filters.FilterSet):
    ordering = django_filters.OrderingFilter(
        fields=(
            ('min_price_usd', 'price'),
            ('trend_order', 'trend'),
        ),
        field_labels={
            'min_price_usd': 'Price',
            'trend_order': 'Trend',
        },
        label='Sort by',
    )

    class Meta:
        model = Product
        fields = []
