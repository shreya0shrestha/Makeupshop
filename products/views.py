from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, get_object_or_404
from .models import Product
from.models import Category
from django.shortcuts import redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login as auth_login
from django.contrib.auth import views as auth_views
from django.contrib.auth import logout
from .forms import ProductForm






def home(request):
    products = Product.objects.all()
    return render(request, 'products/home.html', {'products': products})

# def home(request):
#     products = Product.objects.all()
#     categories = Category.objects.all()
#     featured_products = Product.objects.filter(featured=True)
#     selected_category = request.GET.get('category')

#     if selected_category:
#         products = products.filter(category__slug=selected_category)

#     return render(request, 'products/home.html', {
#         'products': products,
#         'categories': categories,
#         'featured_products': featured_products
#     })


def product_detail(request, id):
    product = get_object_or_404(Product, id=id)
    return render(request, 'products/product_detail.html', {'product': product})

def cart(request):
    cart = request.session.get('cart', {})
    products = []
    total = 0
    for id, quantity in cart.items():
        product = Product.objects.get(id=id)
        product.quantity = quantity
        product.subtotal = product.price * quantity
        total += product.subtotal
        products.append(product)
    return render(request, 'products/cart.html', {'products': products, 'total': total})

def add_to_cart(request, id):
    # Get product
    product = get_object_or_404(Product, id=id)

    # Use session to store cart
    cart = request.session.get('cart', {})
    if str(id) in cart:
        cart[str(id)] += 1
    else:
        cart[str(id)] = 1
    request.session['cart'] = cart

    return redirect('home')  # redirect back to home

# Remove from cart
def remove_from_cart(request, id):
    cart = request.session.get('cart', {})
    if str(id) in cart:
        del cart[str(id)]
        request.session['cart'] = cart
    return redirect('cart')

# Update cart quantity
def update_cart(request, id):
    if request.method == 'POST':
        qty = int(request.POST.get('quantity', 1))
        cart = request.session.get('cart', {})
        if str(id) in cart:
            if qty > 0:
                cart[str(id)] = qty
            else:
                del cart[str(id)]
            request.session['cart'] = cart
    return redirect('cart')

# Cart view
def cart_view(request):
    cart = request.session.get('cart', {})
    products = []
    total = 0
    for id, qty in cart.items():
        p = Product.objects.get(id=id)
        p.quantity = qty
        p.subtotal = qty * p.price
        total += p.subtotal
        products.append(p)
    return render(request, 'products/cart.html', {'products': products, 'total': total})


# Checkout Page
def checkout_view(request):
    cart = request.session.get('cart', {})
    cart_items = []
    total = 0

    for product_id, quantity in cart.items():
        product = get_object_or_404(Product, id=product_id)
        subtotal = product.price * quantity
        total += subtotal
        cart_items.append({
            'product': product,
            'quantity': quantity,
            'subtotal': subtotal
        })

    if request.method == 'POST':
        # For simplicity, we just clear the cart and redirect
        request.session['cart'] = {}
        return redirect('order_confirmation')

    return render(request, 'checkout.html', {'cart_items': cart_items, 'total': total})

# Order Confirmation Page
def order_confirmation(request):
    return render(request, 'order_confirmation.html')

def dashboard(request):
    products = Product.objects.all()
    total_products = products.count()
    total_sales = 0  # If you have an Order model, sum total sales
    context = {
        'products': products,
        'total_products': total_products,
        'total_sales': total_sales
    }
    return render(request, 'products/dashboard.html', context)

def signup(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)  # Log in user after signup
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'products/signup.html', {'form': form})

def logout_view(request):
    logout(request) # type: ignore
    return redirect('home')


def add_product(request):
    form = ProductForm()
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('home')
    return render(request, 'products/add.html', {'form': form})



def edit_product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    form = ProductForm(instance=product)

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            return redirect('home')

    return render(request, 'products/edit.html', {'form': form})


def delete_product(request, pk):
    product = get_object_or_404(Product, pk=pk)

    if request.method == 'POST':
        product.delete()
        return redirect('home')

    return render(request, 'products/delete.html', {'product': product})

