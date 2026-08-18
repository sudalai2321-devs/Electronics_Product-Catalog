# Electronics Product Catalog

A complete Django e-commerce electronics product catalog, built with a modern UI using Bootstrap 5 and Chart.js.

## Features Included:
- **Product Catalog**: Electronics products with categories, brands, and multiple images.
- **Product Comparisons**: Select up to 4 products and compare their specifications and prices side-by-side.
- **Technical Specifications**: Detailed specs defined dynamically per product.
- **Price Tracking**: Automatic tracking of price drops via Django signals. Visualized using a Chart.js line graph on the product page.
- **Customer Ratings**: Users can submit reviews (1-5 stars) and comments. Product averages auto-update.
- **Advanced Search**: Filter products by Category, Brand, Price Range, and sort by price/rating.
- **Wishlist**: Users can add products to their wishlist and view them in their Dashboard.
- **Email Alerts (Price Alerts)**: Users can set a target price for a product. When the product price drops below the target, the system detects it (email sending logic is stubbed out in `models.py` signals).
- **API Integration**: Django REST Framework provides JSON endpoints at `/api/products/`, `/api/categories/`, and `/api/brands/`.

## Prerequisites
- Python 3.8+
- SQLite (configured by default for immediate testing)
- Optional: MySQL (configuration provided in `config/settings.py`)

## Setup Instructions

1. **Activate the Virtual Environment**:
   ```cmd
   cd C:\Users\sudal\.gemini\antigravity\scratch\electronics_store
   .\venv\Scripts\activate
   ```

2. **Database Migration**:
   We have already applied the migrations using SQLite for easy local development. If you wish to switch to MySQL:
   - Create a database in your MySQL server named `electronics_catalog`.
   - Update `config/settings.py` by uncommenting the MySQL DATABASES section and entering your credentials.
   - Run `pip install mysqlclient`.
   - Run `python manage.py migrate`.

3. **Run the Development Server**:
   ```cmd
   python manage.py runserver
   ```
   Access the site at `http://127.0.0.1:8000`.

4. **Admin Access**:
   A superuser has already been created.
   - **URL**: `http://127.0.0.1:8000/admin/`
   - **Username**: `admin`
   - **Password**: `admin`
   
   Log in to start adding actual products, categories, and brands to your store!

## UI/UX Highlights
- **Modern Navbar & Layout**: Clean design utilizing Bootstrap 5 cards, badges, and flexbox.
- **Interactive Price Chart**: The product detail view contains a dynamic `Chart.js` graph rendering the item's historical pricing.
- **Compare Page Grid**: An intuitive side-by-side table that aligns specifications correctly for easy comparison.
