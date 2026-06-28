from django.core.management.base import BaseCommand
from orders.models import Product

CHICKEN = [
    ("Classic Fried Chicken", "Crispy, golden, irresistible.", 8.99),
    ("Spicy Wings (6 pcs)", "Hot, tangy, finger-lickin'.", 7.50),
    ("Grilled Chicken Breast", "Healthy & juicy.", 9.25),
    ("Chicken Burger", "Lettuce, tomato, secret sauce.", 6.99),
    ("Chicken Tenders (5 pcs)", "Kid-friendly favorite.", 7.99),
    ("Whole Roast Chicken", "Feeds the family.", 14.99),
]

class Command(BaseCommand):
    def handle(self, *a, **kw):
        for name, desc, price in CHICKEN:
            Product.objects.get_or_create(name=name, defaults=dict(description=desc, price=price))
        self.stdout.write(self.style.SUCCESS("Seeded 6 products 🍗"))