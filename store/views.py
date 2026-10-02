from decimal import Decimal
from functools import wraps
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from .models import Product, Category

DEFAULT_CATEGORIES = [
    ('Men', 'men', 'Everyday essentials, tailored shirts, denim and more.', 'images/men.png'),
    ('Women', 'women', 'Ethnic, western, and everything chic.', 'images/women.png'),
    ('Kids', 'kids', 'Playful styles for every little adventure.', 'images/kids.png'),
]

def ensure_categories():
    for name, slug, description, image in DEFAULT_CATEGORIES:
        Category.objects.get_or_create(slug=slug, defaults={'name': name, 'description': description, 'image_url': image})

def home(request):
    ensure_categories()
    query = request.GET.get('q', '').strip()
    products = Product.objects.all().order_by('-id')
    if query:
        products = products.filter(name__icontains=query)
    return render(request, 'home.html', {'products': products[:24], 'categories': Category.objects.filter(is_active=True), 'query': query})

def category_page(request, slug, template):
    ensure_categories()
    category = get_object_or_404(Category, slug=slug)
    if category.under_maintenance:
        return render(request, 'under_maintenance.html', {'category': category})
    return render(request, template, {'category': category})

def category_men(request): return category_page(request, 'men', 'category-men.html')
def category_women(request): return category_page(request, 'women', 'category-women.html')
def category_kids(request): return category_page(request, 'kids', 'category-kids.html')
def under_maintenance(request): return render(request, 'under_maintenance.html')

def login(request):
    if request.user.is_authenticated: return redirect('home')
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user:
            auth_login(request, user)
            return redirect(request.POST.get('next') or 'home')
        messages.error(request, 'Invalid username or password.')
    return render(request, 'login.html')

def register(request):
    if request.user.is_authenticated: return redirect('home')
    form = UserCreationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        auth_login(request, user)
        return redirect('home')
    return render(request, 'register.html', {'form': form})

def logout(request):
    auth_logout(request)
    return redirect('home')

def category_management(request):
    ensure_categories()
    return render(request, 'category_management.html', {'categories': Category.objects.all()})

def category_toggle(request):
    if request.method == 'POST':
        category = get_object_or_404(Category, id=request.POST.get('category_id'))
        toggle_type = request.POST.get('toggle_type')
        if toggle_type == 'active': category.is_active = request.POST.get('is_active') == 'on'
        elif toggle_type == 'maintenance': category.under_maintenance = request.POST.get('under_maintenance') == 'on'
        category.save(update_fields=['is_active', 'under_maintenance'])
        messages.success(request, f'Category "{category.name}" updated.')
    return redirect('category_management')

def cart_items(request):
    ids = request.session.get('cart', {})
    products = Product.objects.filter(id__in=[int(i) for i in ids])
    return [(p, int(ids.get(str(p.id), 0))) for p in products]

def cart(request):
    items = cart_items(request)
    total = sum(p.price * qty for p, qty in items)
    return render(request, 'cart.html', {'items': items, 'total': total})

def cart_add(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart_data = request.session.get('cart', {})
    key = str(product.id)
    cart_data[key] = min(int(cart_data.get(key, 0)) + max(int(request.POST.get('quantity', 1)), 1), 99)
    request.session['cart'] = cart_data
    messages.success(request, f'{product.name} added to your cart.')
    return redirect(request.POST.get('next') or 'cart')

def cart_update(request, product_id):
    cart_data = request.session.get('cart', {})
    quantity = max(int(request.POST.get('quantity', 0)), 0)
    if quantity: cart_data[str(product_id)] = min(quantity, 99)
    else: cart_data.pop(str(product_id), None)
    request.session['cart'] = cart_data
    return redirect('cart')

def cart_clear(request):
    request.session['cart'] = {}
    return redirect('cart')

def upload(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        price = request.POST.get('price', '').strip()
        if not name or not price:
            messages.error(request, 'Product name and price are required.')
        else:
            Product.objects.create(name=name, description=request.POST.get('description', ''), price=Decimal(price), image_url=request.POST.get('image_url', ''))
            messages.success(request, f'{name} was added to the catalog.')
            return redirect('upload')
    return render(request, 'upload.html')

def mens_tshirts(request): return render(request, 'mens-tshirts.html')
def mens_shirts(request): return render(request, 'mens-shirts.html')
def mens_jeans(request): return render(request, 'mens-Jeans.html')
def womens_ethnicware(request): return render(request, 'women-ethnicware.html')
def womens_westernware(request): return render(request, 'women-westernware.html')
def womens_footwear(request): return render(request, 'women-footware.html')
def kids_tshirts(request): return render(request, 'kids-tshirts.html')
def kids_dresses(request): return render(request, 'kids-dress.html')
def kids_toys(request): return render(request, 'kids-toys.html')
def kids_footwear(request): return render(request, 'kids-footware.html')

def mens_shirt1_detailed(request):
    return render(request, 'mens-shirt1-detailed.html')

def mens_shirt2_detailed(request):
    return render(request, 'mens-shirt2-detailed.html')

def mens_shirt3_detailed(request):
    return render(request, 'mens-shirt3-detailed.html')

def mens_shirt4_detailed(request):
    return render(request, 'mens-shirt4-detailed.html')

def mens_shirt5_detailed(request):
    return render(request, 'mens-shirt5-detailed.html')

def mens_shirt6_detailed(request):
    return render(request, 'mens-shirt6-detailed.html')

def mens_shirt7_detailed(request):
    return render(request, 'mens-shirt7-detailed.html')

def mens_shirt8_detailed(request):
    return render(request, 'mens-shirt8-detailed.html')

def mens_tshirt1_detailed(request):
    return render(request, 'mens-tshirt1-detailed.html')

def mens_tshirt2_detailed(request):
    return render(request, 'mens-tshirt2-detailed.html')

def mens_tshirt3_detailed(request):
    return render(request, 'mens-tshirt3-detailed.html')

def mens_tshirt4_detailed(request):
    return render(request, 'mens-tshirt4-detailed.html')

def mens_tshirt5_detailed(request):
    return render(request, 'mens-tshirt5-detailed.html')

def mens_tshirt6_detailed(request):
    return render(request, 'mens-tshirt6-detailed.html')

def mens_tshirt7_detailed(request):
    return render(request, 'mens-tshirt7-detailed.html')

def mens_tshirt8_detailed(request):
    return render(request, 'mens-tshirt8-detailed.html')

def mens_jeans1_detailed(request):
    return render(request, 'mens-jeans1-detailed.html')

def mens_jeans2_detailed(request):
    return render(request, 'mens-jeans2-detailed.html')

def mens_jeans3_detailed(request):
    return render(request, 'mens-jeans3-detailed.html')

def mens_jeans4_detailed(request):
    return render(request, 'mens-jeans4-detailed.html')

def mens_jeans5_detailed(request):
    return render(request, 'mens-jeans5-detailed.html')

def mens_jeans6_detailed(request):
    return render(request, 'mens-jeans6-detailed.html')

def womens_ethnicware1_detailed(request):
    return render(request, 'womens-ethnicware1-detailed.html')

def womens_ethnicware2_detailed(request):
    return render(request, 'womens-ethnicware2-detailed.html')

def womens_ethnicware3_detailed(request):
    return render(request, 'womens-ethnicware3-detailed.html')

def womens_ethnicware4_detailed(request):
    return render(request, 'womens-ethnicware4-detailed.html')

def womens_ethnicware5_detailed(request):
    return render(request, 'womens-ethnicware5-detailed.html')

def womens_ethnicware6_detailed(request):
    return render(request, 'womens-ethnicware6-detailed.html')

def womens_ethnicware7_detailed(request):
    return render(request, 'womens-ethnicware7-detailed.html')

def womens_ethnicware8_detailed(request):
    return render(request, 'womens-ethnicware8-detailed.html')

def womens_westernware1_detailed(request):
    return render(request, 'womens-westernware1-detailed.html')

def womens_westernware2_detailed(request):
    return render(request, 'womens-westernware2-detailed.html')

def womens_westernware3_detailed(request):
    return render(request, 'womens-westernware3-detailed.html')

def womens_westernware4_detailed(request):
    return render(request, 'womens-westernware4-detailed.html')

def womens_westernware5_detailed(request):
    return render(request, 'womens-westernware5-detailed.html')

def womens_westernware6_detailed(request):
    return render(request, 'womens-westernware6-detailed.html')

def womens_westernware7_detailed(request):
    return render(request, 'womens-westernware7-detailed.html')

def womens_westernware8_detailed(request):
    return render(request, 'womens-westernware8-detailed.html')

def womens_footwear1_detailed(request):
    return render(request, 'womens-footwear1-detailed.html')

def womens_footwear2_detailed(request):
    return render(request, 'womens-footwear2-detailed.html')

def womens_footwear3_detailed(request):
    return render(request, 'womens-footwear3-detailed.html')

def womens_footwear4_detailed(request):
    return render(request, 'womens-footwear4-detailed.html')

def womens_footwear5_detailed(request):
    return render(request, 'womens-footwear5-detailed.html')

def womens_footwear6_detailed(request):
    return render(request, 'womens-footwear6-detailed.html')

def womens_footwear7_detailed(request):
    return render(request, 'womens-footwear7-detailed.html')

def womens_footwear8_detailed(request):
    return render(request, 'womens-footwear8-detailed.html')

def kids_tshirt1_detailed(request):
    return render(request, 'kids-tshirts1-detailed.html')

def kids_tshirt2_detailed(request):
    return render(request, 'kids-tshirts2-detailed.html')

def kids_tshirt3_detailed(request):
    return render(request, 'kids-tshirts3-detailed.html')

def kids_tshirt4_detailed(request):
    return render(request, 'kids-tshirts4-detailed.html')

def kids_tshirt5_detailed(request):
    return render(request, 'kids-tshirts5-detailed.html')

def kids_tshirt6_detailed(request):
    return render(request, 'kids-tshirts6-detailed.html')

def kids_tshirt7_detailed(request):
    return render(request, 'kids-tshirts7-detailed.html')

def kids_tshirt8_detailed(request):
    return render(request, 'kids-tshirts8-detailed.html')

def kids_dress1_detailed(request):
    return render(request, 'kids-dress1-detailed.html')

def kids_dress2_detailed(request):
    return render(request, 'kids-dress2-detailed.html')

def kids_dress3_detailed(request):
    return render(request, 'kids-dress3-detailed.html')

def kids_dress4_detailed(request):
    return render(request, 'kids-dress4-detailed.html')

def kids_dress5_detailed(request):
    return render(request, 'kids-dress5-detailed.html')

def kids_dress6_detailed(request):
    return render(request, 'kids-dress6-detailed.html')

def kids_dress7_detailed(request):
    return render(request, 'kids-dress7-detailed.html')

def kids_dress8_detailed(request):
    return render(request, 'kids-dress8-detailed.html')

def kids_toys1_detailed(request):
    return render(request, 'kids-toys1-detailed.html')

def kids_toys2_detailed(request):
    return render(request, 'kids-toys2-detailed.html')

def kids_toys3_detailed(request):
    return render(request, 'kids-toys3-detailed.html')

def kids_toys4_detailed(request):
    return render(request, 'kids-toys4-detailed.html')

def kids_toys5_detailed(request):
    return render(request, 'kids-toys5-detailed.html')

def kids_toys6_detailed(request):
    return render(request, 'kids-toys6-detailed.html')

def kids_toys7_detailed(request):
    return render(request, 'kids-toys7-detailed.html')

def kids_toys8_detailed(request):
    return render(request, 'kids-toys8-detailed.html')

def kids_footware1_detailed(request):
    return render(request, 'kids-footware1-detailed.html')

def kids_footware2_detailed(request):
    return render(request, 'kids-footware2-detailed.html')

def kids_footware3_detailed(request):
    return render(request, 'kids-footware3-detailed.html')

def kids_footware4_detailed(request):
    return render(request, 'kids-footware4-detailed.html')

def kids_footware5_detailed(request):
    return render(request, 'kids-footware5-detailed.html')

def kids_footware6_detailed(request):
    return render(request, 'kids-footware6-detailed.html')

def kids_footware7_detailed(request):
    return render(request, 'kids-footware7-detailed.html')

def kids_footware8_detailed(request):
    return render(request, 'kids-footware8-detailed.html')
