import os
import sys
import django
import random
import urllib.request
from django.utils.text import slugify
from django.core.files.base import ContentFile

# Set up Django environment
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from catalog.models import Category, Brand, Product, ProductSpecification

# Make sure media directory exists
media_products_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'media', 'products')
os.makedirs(media_products_dir, exist_ok=True)

# Add more products
cat_gaming, _ = Category.objects.update_or_create(slug='gaming', defaults={'name': 'Gaming', 'description': 'Consoles and gaming gear.'})
brand_nintendo, _ = Brand.objects.update_or_create(name='Nintendo', defaults={'website': 'https://nintendo.com'})
brand_microsoft, _ = Brand.objects.update_or_create(name='Microsoft', defaults={'website': 'https://microsoft.com'})
cat_audio = Category.objects.get(slug='audio')
brand_bose, _ = Brand.objects.update_or_create(name='Bose', defaults={'website': 'https://bose.com'})

more_products_data = [
    {'name': 'Nintendo Switch OLED', 'brand': brand_nintendo, 'category': cat_gaming, 'price': 349.99, 'desc': 'Play at home or on the go with a vibrant OLED screen.', 'specs': {'Screen': '7-inch OLED', 'Storage': '64GB', 'Battery': 'Up to 9 hours'}},
    {'name': 'Xbox Series X', 'brand': brand_microsoft, 'category': cat_gaming, 'price': 499.99, 'desc': 'The fastest, most powerful Xbox ever.', 'specs': {'Resolution': 'True 4K', 'Storage': '1TB Custom NVME SSD', 'FPS': 'Up to 120 FPS'}},
    {'name': 'Bose QuietComfort Ultra', 'brand': brand_bose, 'category': cat_audio, 'price': 429.00, 'desc': 'World-class noise cancellation and breakthrough spatial audio.', 'specs': {'Type': 'Over-Ear', 'Battery Life': '24 hours', 'Noise Cancelling': 'Yes'}},
    {'name': 'Surface Pro 9', 'brand': brand_microsoft, 'category': Category.objects.get(slug='laptops'), 'price': 1099.99, 'desc': 'The laptop-level performance you need, with tablet flexibility.', 'specs': {'Screen': '13-inch PixelSense', 'Processor': 'Intel Core i5', 'RAM': '8GB'}},
]

for p_data in more_products_data:
    p, created = Product.objects.update_or_create(
        slug=slugify(p_data['name']),
        defaults={
            'name': p_data['name'],
            'category': p_data['category'],
            'brand': p_data['brand'],
            'price': p_data['price'],
            'description': p_data['desc'],
            'stock': random.randint(10, 30),
            'is_featured': True,
            'is_active': True,
        }
    )
    ProductSpecification.objects.filter(product=p).delete()
    for key, val in p_data['specs'].items():
        ProductSpecification.objects.create(product=p, key=key, value=val)

# Now attach images to ALL products
print("Downloading images for products...")
for product in Product.objects.all():
    # Only download if no image exists
    if not product.image:
        image_url = f"https://picsum.photos/seed/{product.slug}/600/400"
        try:
            print(f"Downloading image for {product.name}...")
            response = urllib.request.urlopen(image_url)
            image_content = response.read()
            
            # Save the image to the product
            file_name = f"{product.slug}.jpg"
            product.image.save(file_name, ContentFile(image_content), save=True)
        except Exception as e:
            print(f"Failed to download image for {product.name}: {e}")

print('Successfully populated database with more products and images!')
