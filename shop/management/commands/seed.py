from io import BytesIO
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from PIL import Image, ImageDraw
from shop.models import Product

class Command(BaseCommand):
    help = "Add demo products"
    def handle(self, *args, **kwargs):
        data = [("Cotton T-shirt", 450), ("Denim Jeans", 1200), ("Leather Wallet", 650),
                ("Wrist Watch", 1850), ("Backpack", 1400), ("Headphones", 2200),
                ("Water Bottle", 300), ("Sneakers", 2500), ("Sunglasses", 550), ("Desk Lamp", 900)]
        for n, (name, price) in enumerate(data):
            p, new = Product.objects.get_or_create(name=name, defaults={
                "price": price, "featured": n < 8, "description": f"Good quality {name.lower()}."})
            if new:
                img = Image.new("RGB", (600, 450), (40 + n * 17, 110, 200 - n * 13))
                ImageDraw.Draw(img).text((40, 200), name, fill="white", font_size=56)
                buf = BytesIO()
                img.save(buf, "PNG")
                p.image.save(f"demo{n}.png", ContentFile(buf.getvalue()))
        self.stdout.write("Demo products ready.")
