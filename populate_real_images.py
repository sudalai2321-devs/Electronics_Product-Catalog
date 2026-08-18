import os
import sys
import django
import urllib.request
import json
from django.utils.text import slugify
from django.core.files.base import ContentFile

# Set up Django environment
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from catalog.models import Category, Brand, Product, ProductSpecification, ProductImage

# First, clear existing products to have a clean slate of REAL products
print("Clearing old dummy products...")
Product.objects.all().delete()
Category.objects.all().delete()
Brand.objects.all().delete()

categories_to_fetch = {
    'smartphones': 'Smartphones',
    'laptops': 'Laptops',
    'tablets': 'Tablets',
    'mobile-accessories': 'Accessories'
}

for cat_slug, cat_name in categories_to_fetch.items():
    print(f"Fetching {cat_name} from DummyJSON...")
    url = f"https://dummyjson.com/products/category/{cat_slug}"
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    
    try:
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            
            # Create category
            django_cat, _ = Category.objects.get_or_create(
                name=cat_name,
                slug=slugify(cat_name)
            )
            
            for p_data in data.get('products', []):
                brand_name = p_data.get('brand') or 'Generic'
                brand, _ = Brand.objects.get_or_create(
                    name=brand_name
                )
                
                # Extract image URL
                thumbnail_url = p_data.get('thumbnail')
                images = p_data.get('images', [])
                
                # Create product
                product_slug = slugify(p_data['title'])
                
                # Check uniqueness of slug
                count = 1
                orig_slug = product_slug
                while Product.objects.filter(slug=product_slug).exists():
                    product_slug = f"{orig_slug}-{count}"
                    count += 1
                
                product = Product.objects.create(
                    name=p_data['title'],
                    slug=product_slug,
                    category=django_cat,
                    brand=brand,
                    description=p_data.get('description', ''),
                    price=float(p_data.get('price', 0)),
                    discount_price=None, # We can omit this for now
                    stock=p_data.get('stock', 10),
                    is_active=True,
                    is_featured=(p_data.get('rating', 0) > 4.5),
                    average_rating=p_data.get('rating', 0),
                    total_reviews=len(p_data.get('reviews', []))
                )
                
                # Specs
                ProductSpecification.objects.create(product=product, key="Weight", value=f"{p_data.get('weight', 'N/A')}g")
                ProductSpecification.objects.create(product=product, key="Warranty", value=p_data.get('warrantyInformation', 'N/A'))
                ProductSpecification.objects.create(product=product, key="Shipping", value=p_data.get('shippingInformation', 'N/A'))
                ProductSpecification.objects.create(product=product, key="Return Policy", value=p_data.get('returnPolicy', 'N/A'))
                
                # Download main thumbnail
                if thumbnail_url:
                    try:
                        print(f"  Downloading thumbnail for {product.name}...")
                        img_req = urllib.request.Request(thumbnail_url, headers={'User-Agent': 'Mozilla/5.0'})
                        with urllib.request.urlopen(img_req) as img_resp:
                            img_content = img_resp.read()
                            ext = thumbnail_url.split('.')[-1]
                            product.image.save(f"{product.slug}.{ext}", ContentFile(img_content), save=True)
                    except Exception as e:
                        print(f"  Failed to download thumbnail: {e}")
                
                # Download additional images
                for i, img_url in enumerate(images):
                    if img_url == thumbnail_url: continue
                    try:
                        print(f"  Downloading extra image {i} for {product.name}...")
                        img_req = urllib.request.Request(img_url, headers={'User-Agent': 'Mozilla/5.0'})
                        with urllib.request.urlopen(img_req) as img_resp:
                            img_content = img_resp.read()
                            ext = img_url.split('.')[-1]
                            
                            p_image = ProductImage(product=product, is_primary=False)
                            p_image.image.save(f"{product.slug}_{i}.{ext}", ContentFile(img_content), save=True)
                    except Exception as e:
                        print(f"  Failed to download extra image: {e}")
                        
    except Exception as e:
        print(f"Failed to fetch {cat_name}: {e}")

print('Successfully populated database with real products and real images from DummyJSON!')
