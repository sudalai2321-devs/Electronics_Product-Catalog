import os
import sys
import django
import random
from django.utils.text import slugify

# Set up Django environment
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from catalog.models import Category, Brand, Product, ProductSpecification

# Categories
cat_laptops, _ = Category.objects.update_or_create(slug='laptops', defaults={'name': 'Laptops', 'description': 'High-performance laptops for work and play.'})
cat_phones, _ = Category.objects.update_or_create(slug='smartphones', defaults={'name': 'Smartphones', 'description': 'The latest smartphones.'})
cat_audio, _ = Category.objects.update_or_create(slug='audio', defaults={'name': 'Audio', 'description': 'Headphones, speakers, and soundbars.'})
cat_accessories, _ = Category.objects.update_or_create(slug='accessories', defaults={'name': 'Accessories', 'description': 'Monitors, keyboards, mice, and more.'})

# Brands
brand_apple, _ = Brand.objects.update_or_create(name='Apple', defaults={'website': 'https://apple.com'})
brand_samsung, _ = Brand.objects.update_or_create(name='Samsung', defaults={'website': 'https://samsung.com'})
brand_sony, _ = Brand.objects.update_or_create(name='Sony', defaults={'website': 'https://sony.com'})
brand_dell, _ = Brand.objects.update_or_create(name='Dell', defaults={'website': 'https://dell.com'})
brand_logitech, _ = Brand.objects.update_or_create(name='Logitech', defaults={'website': 'https://logitech.com'})

products_data = [
    {'name': 'MacBook Pro 16', 'brand': brand_apple, 'category': cat_laptops, 'price': 2499.00, 'desc': 'Supercharged by M3 Pro or M3 Max.', 'specs': {'RAM': '16GB', 'Storage': '512GB SSD', 'Processor': 'M3 Pro'}},
    {'name': 'MacBook Air M2', 'brand': brand_apple, 'category': cat_laptops, 'price': 1099.00, 'desc': 'Strikingly thin and brings exceptional speed.', 'specs': {'RAM': '8GB', 'Storage': '256GB SSD', 'Processor': 'M2'}},
    {'name': 'Dell XPS 15', 'brand': brand_dell, 'category': cat_laptops, 'price': 1899.00, 'desc': '15.6-inch performance laptop with a stunning OLED display.', 'specs': {'RAM': '16GB', 'Storage': '1TB SSD', 'Processor': 'Intel Core i7', 'GPU': 'RTX 4050'}},
    {'name': 'iPhone 15 Pro', 'brand': brand_apple, 'category': cat_phones, 'price': 999.00, 'desc': 'Titanium design. A17 Pro chip.', 'specs': {'Display': '6.1-inch OLED', 'Camera': '48MP Main', 'Chip': 'A17 Pro'}},
    {'name': 'Samsung Galaxy S24 Ultra', 'brand': brand_samsung, 'category': cat_phones, 'price': 1299.00, 'desc': 'Welcome to the era of mobile AI.', 'specs': {'Display': '6.8-inch AMOLED', 'Camera': '200MP Main', 'Chip': 'Snapdragon 8 Gen 3'}},
    {'name': 'Sony WH-1000XM5', 'brand': brand_sony, 'category': cat_audio, 'price': 398.00, 'discount_price': 348.00, 'desc': 'Industry leading noise cancellation headphones.', 'specs': {'Type': 'Over-Ear', 'Battery Life': '30 hours', 'Noise Cancelling': 'Yes'}},
    {'name': 'AirPods Pro (2nd Gen)', 'brand': brand_apple, 'category': cat_audio, 'price': 249.00, 'desc': 'Richer audio experience, up to 2x more Active Noise Cancellation.', 'specs': {'Type': 'In-Ear', 'Battery Life': '6 hours', 'Noise Cancelling': 'Yes'}},
    {'name': 'Logitech MX Master 3S', 'brand': brand_logitech, 'category': cat_accessories, 'price': 99.99, 'desc': 'An iconic mouse remastered for ultimate tactility.', 'specs': {'Sensor': '8000 DPI Darkfield', 'Buttons': '7', 'Connectivity': 'Bluetooth / USB'}},
    {'name': 'Samsung 49 Odyssey G9', 'brand': brand_samsung, 'category': cat_accessories, 'price': 1399.00, 'desc': 'Dual QHD Curved Gaming Monitor.', 'specs': {'Size': '49-inch', 'Refresh Rate': '240Hz', 'Resolution': '5120x1440'}},
    {'name': 'Dell UltraSharp 27', 'brand': brand_dell, 'category': cat_accessories, 'price': 549.00, 'desc': '4K USB-C Hub Monitor.', 'specs': {'Size': '27-inch', 'Refresh Rate': '60Hz', 'Resolution': '3840x2160'}},
]

for p_data in products_data:
    p, created = Product.objects.update_or_create(
        slug=slugify(p_data['name']),
        defaults={
            'name': p_data['name'],
            'category': p_data['category'],
            'brand': p_data['brand'],
            'price': p_data['price'],
            'discount_price': p_data.get('discount_price'),
            'description': p_data['desc'],
            'stock': random.randint(5, 50),
            'is_featured': random.choice([True, False]),
            'is_active': True,
        }
    )
    
    # clear existing specs and recreate
    ProductSpecification.objects.filter(product=p).delete()
    for key, val in p_data['specs'].items():
        ProductSpecification.objects.create(product=p, key=key, value=val)

print('Successfully populated database with more products!')
