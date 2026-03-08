import asyncio

from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone

from apps.prices.utils import PriceManager
from apps.products.models import PriceAlert
from apps.prices.models import ProductDailyStats


@shared_task
def check_price_alerts():
    alerts = PriceAlert.objects.filter(is_sent=False).select_related("user", "product")

    for alert in alerts:
        daily_stats = ProductDailyStats.objects\
            .filter(product=alert.product, date=timezone.now().date())\
            .first()

        if not daily_stats:
            continue

        current_price = daily_stats.min_price_usd
        if current_price <= alert.target_price:
            send_mail(
                subject=f"Price dropped for {alert.product.name}",
                message=(
                    f"The price for '{alert.product.name}' is now {current_price}$.\n"
                    f"Your alert was set for {alert.target_price}$."
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[alert.user.email],
            )
            alert.is_sent = True
            alert.save(update_fields=["is_sent"])


@shared_task
def collect_prices():
    asyncio.run(PriceManager().process_prices())
