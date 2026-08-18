from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView, TemplateView
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from .models import Category, Brand, Product, ProductSpecification, PriceHistory, Review, Wishlist, PriceAlert

class HomeView(TemplateView):
    template_name = 'catalog/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['featured_products'] = Product.objects.filter(is_active=True, is_featured=True)[:8]
        context['categories'] = Category.objects.all()
        context['brands'] = Brand.objects.all()
        return context

class ProductListView(ListView):
    model = Product
    template_name = 'catalog/product_list.html'
    context_object_name = 'products'
    paginate_by = 12

    def get_queryset(self):
        queryset = Product.objects.filter(is_active=True)
        
        # Filtering
        q = self.request.GET.get('q')
        if q:
            queryset = queryset.filter(name__icontains=q)
            
        category = self.request.GET.get('category')
        if category:
            queryset = queryset.filter(category__slug=category)
            
        brand = self.request.GET.get('brand')
        if brand:
            queryset = queryset.filter(brand__name=brand)
            
        min_price = self.request.GET.get('min_price')
        if min_price:
            queryset = queryset.filter(price__gte=min_price)
            
        max_price = self.request.GET.get('max_price')
        if max_price:
            queryset = queryset.filter(price__lte=max_price)
            
        # Sorting
        sort = self.request.GET.get('sort')
        if sort == 'price_asc':
            queryset = queryset.order_by('price')
        elif sort == 'price_desc':
            queryset = queryset.order_by('-price')
        elif sort == 'rating':
            queryset = queryset.order_by('-average_rating')
            
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        context['brands'] = Brand.objects.all()
        return context

class ProductDetailView(DetailView):
    model = Product
    template_name = 'catalog/product_detail.html'
    context_object_name = 'product'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        product = self.get_object()
        context['specifications'] = product.specifications.all()
        context['reviews'] = product.reviews.all()
        context['images'] = product.images.all()
        
        # Get price history for Chart.js
        history = product.price_history.all().order_by('changed_at')
        labels = [h.changed_at.strftime("%Y-%m-%d") for h in history]
        prices = [float(h.new_price) for h in history]
        
        # Add initial price if available
        if history.exists():
            labels.insert(0, product.created_at.strftime("%Y-%m-%d"))
            prices.insert(0, float(history.first().old_price))
        else:
            labels = [product.created_at.strftime("%Y-%m-%d"), timezone.now().strftime("%Y-%m-%d")]
            prices = [float(product.price), float(product.price)]

        context['price_history_labels'] = labels
        context['price_history_data'] = prices
        
        if self.request.user.is_authenticated:
            context['in_wishlist'] = Wishlist.objects.filter(user=self.request.user, product=product).exists()
            context['price_alert'] = PriceAlert.objects.filter(user=self.request.user, product=product, is_active=True).first()
            
        return context

def compare_products(request):
    product_ids = request.GET.getlist('id')
    if not product_ids:
        # Check session
        product_ids = request.session.get('compare_ids', [])
        
    products = Product.objects.filter(id__in=product_ids)
    
    # Get all distinct specification keys across these products
    spec_keys = ProductSpecification.objects.filter(product__in=products).values_list('key', flat=True).distinct()
    
    specs_dict = {}
    for key in spec_keys:
        specs_dict[key] = {}
        for p in products:
            spec = p.specifications.filter(key=key).first()
            specs_dict[key][p.id] = spec.value if spec else '-'
            
    context = {
        'products': products,
        'specs_dict': specs_dict,
    }
    return render(request, 'catalog/compare.html', context)

@login_required
def add_to_compare(request, product_id):
    compare_ids = request.session.get('compare_ids', [])
    if str(product_id) not in compare_ids:
        if len(compare_ids) >= 4:
            messages.warning(request, "You can only compare up to 4 products.")
        else:
            compare_ids.append(str(product_id))
            request.session['compare_ids'] = compare_ids
            messages.success(request, "Product added to compare list.")
    return redirect(request.META.get('HTTP_REFERER', '/'))

@login_required
def remove_from_compare(request, product_id):
    compare_ids = request.session.get('compare_ids', [])
    if str(product_id) in compare_ids:
        compare_ids.remove(str(product_id))
        request.session['compare_ids'] = compare_ids
        messages.success(request, "Product removed from compare list.")
    return redirect('compare_products')

@login_required
def clear_compare(request):
    request.session['compare_ids'] = []
    return redirect('compare_products')

@login_required
def toggle_wishlist(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    wishlist_item = Wishlist.objects.filter(user=request.user, product=product).first()
    
    if wishlist_item:
        wishlist_item.delete()
        messages.success(request, f"{product.name} removed from your wishlist.")
    else:
        Wishlist.objects.create(user=request.user, product=product)
        messages.success(request, f"{product.name} added to your wishlist.")
        
    return redirect(request.META.get('HTTP_REFERER', 'product_detail', slug=product.slug))

@login_required
def add_review(request, product_id):
    if request.method == 'POST':
        product = get_object_or_404(Product, id=product_id)
        rating = request.POST.get('rating')
        comment = request.POST.get('comment')
        
        review, created = Review.objects.update_or_create(
            product=product, user=request.user,
            defaults={'rating': rating, 'comment': comment}
        )
        messages.success(request, "Your review has been saved.")
        return redirect('product_detail', slug=product.slug)
    return redirect('home')

@login_required
def set_price_alert(request, product_id):
    if request.method == 'POST':
        product = get_object_or_404(Product, id=product_id)
        target_price = request.POST.get('target_price')
        
        alert, created = PriceAlert.objects.update_or_create(
            product=product, user=request.user,
            defaults={'target_price': target_price, 'is_active': True}
        )
        messages.success(request, f"Price alert set for ${target_price}.")
        return redirect('product_detail', slug=product.slug)
    return redirect('home')

class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'catalog/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['wishlist'] = Wishlist.objects.filter(user=self.request.user)
        context['price_alerts'] = PriceAlert.objects.filter(user=self.request.user)
        return context
