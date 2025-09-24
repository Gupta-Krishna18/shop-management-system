from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from .forms import RegisterForm
from django.contrib import messages
from core.cart import Cart
from .models import Product
from .models import Category
from django.views.decorators.http import require_POST
from .models import Order, OrderItem
from core.cart import Cart
from django.contrib.auth.decorators import login_required
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.shortcuts import render
from .models import Product, Order
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.forms import AuthenticationForm
from .forms import LoginForm
from django.contrib.auth import login, authenticate
from django.shortcuts import render, redirect
from django.contrib import messages

def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  
            return redirect('home')
    else:
        form = RegisterForm()
    return render(request, 'user/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, "Successfully logged in.")
            return redirect('home')
        else:
            messages.error(request, "Invalid credentials.")
    else:
        form = LoginForm()

    return render(request, 'user/login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('login')

def home_view(request):
    products = Product.objects.all().order_by('-created_at')
    categories = Category.objects.all()
    return render(request, 'user/home.html', {'products': products, 'categories': categories})

def about_view(request):
    return render(request, 'user/about.html')

def contact_view(request):
    return render(request, 'user/contact.html')


@require_POST
def cart_add(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.add(product=product, quantity=1)
    return redirect('cart_detail')

def cart_remove(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.remove(product)
    return redirect('cart_detail')

def cart_detail(request):
    cart = Cart(request)
    return render(request, 'user/cart.html', {'cart': cart})

def product_list(request):
    query = request.GET.get('q', '').strip()
    category_id = request.GET.get('category')
    products = Product.objects.all()
    if query:
        products = products.filter(name__icontains=query)
    if category_id:
        products = products.filter(category_id=category_id)
    categories = Category.objects.all()
    return render(request, 'user/product_list.html', {
        'products': products,
        'categories': categories,
        'selected_category': int(category_id) if category_id else None,
        'query': query,
    })

# from django.contrib import messages

@login_required
def place_order(request):
    cart = Cart(request)
    if len(cart) == 0:
        messages.warning(request, "Your cart is empty.")
        return redirect('cart_detail')

    removed_items = []

    for item in list(cart):  # Make a copy since we may modify the cart
        product = item['product']
        if item['quantity'] > product.stock:
            removed_items.append(product.name)
            cart.remove(product)

    if removed_items:
        messages.error(request, f"These items were removed due to insufficient stock: {', '.join(removed_items)}")
        return redirect('cart_detail')

    total = cart.get_total_price()
    order = Order.objects.create(user=request.user, total_amount=total)

    for item in cart:
        OrderItem.objects.create(
            order=order,
            product=item['product'],
            quantity=item['quantity'],
            price=item['price']
        )
        item['product'].stock -= item['quantity']
        item['product'].save()

    cart.clear()
    return render(request, 'user/order_success.html', {'order': order})

@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'user/order_history.html', {'orders': orders})

@staff_member_required
def admin_dashboard(request):
    total_orders = Order.objects.count()
    total_products = Product.objects.count()
    return render(request, 'adminpanel/dashboard.html', {
        'total_orders': total_orders,
        'total_products': total_products,
    })

@staff_member_required
def manage_products(request):
    products = Product.objects.all()
    return render(request, 'adminpanel/manage_products.html', {'products': products})

@staff_member_required
def manage_orders(request):
    orders = Order.objects.all().order_by('-created_at')
    return render(request, 'adminpanel/manage_orders.html', {'orders': orders})

@staff_member_required
def order_detail(request, order_id):
    order = Order.objects.get(id=order_id)
    order_items = order.items.all()
    return render(request, 'adminpanel/order_detail.html', {
        'order': order,
        'order_items': order_items
    })