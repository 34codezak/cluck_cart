from django.shortcuts import render, redirect, get_object_or_404
from decimal import Decimal
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import CustomerRegistrationForm, CustomerLoginForm
from .models import Product, Order, OrderItem

def _cart(request):
    """Cart lives in the session: {product_id: quantity}"""
    return request.session.setdefault('cart', {})

def menu(request):
    products = Product.objects.filter(is_available=True)
    return render(request, 'orders/menu.html', {'products': products})

# Add to cart
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_available=True)
    cart = _cart(request)
    qty = int(request.POST.get('quantity', 1))
    cart[str(product.id)] = cart.get(str(product.id), 0) + qty
    request.session.modified = True
    messages.success(request, f"Added {qty}* {product.name} to cart")
    
    return render(request, 'orders/menu.html')

def cart(request):
    cart = _cart(request)
    items = []
    total = Decimal('0.00')
    for pid, qty in cart.items():
        try:
            p = Product.objects.get(id=pid)
            sub = p.price * qty
            items.append({'product': p, 'qty': qty, 'subtotal': sub})
            total += sub 

        except Product.DoesNotExist:
            pass
    
    return render(request, 'orders/cart.html', {'items': items, 'total': total})

def remove_from_cart(request, product_id):
    cart = _cart(request)
    cart.pop(str(product_id), None)
    request.session.modified = True
    return redirect('cart')

@login_required
def checkout(request):
    cart = _cart(request)
    if not cart:
        messages.warning(request, "Your basket is empty.")
        return redirect('menu')
    
    order = Order.objects.create(user=request.user)
    total = Decimal('0.00')
    for pid, qty in cart.items():
        try:
            p = Product.objects.get(id=pid)
            OrderItem.objects.create(order=order, product=p, quantity=qty, price=p.price)
            total += p.price * qty

        except Product.DoesNotExist:
            pass

        order.total = total
        order.save()

        request.session['cart'] = {} # clear cart
        request.session.modified = True
        messages.success(request, f"Order #{order.id} placed! Thank you.")
        return redirect('my_orders')
    
@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'orders/orders.html', {'orders': orders})

def cart_count(request):
    """Used in the base template via a context processor"""
    return {'cart_count': sum(_cart(request).values())}


# ------ AUTH -------
def customer_register(request):
    if request.user.is_authenticated:
        return redirect('menu')
    if request.method == 'POST':
        form = CustomerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome to Cluck, {user.first_name}!")
            return redirect('menu')
    else:
        form = CustomerRegistrationForm()
    return render(request, 'registration/register.html', {'form': form})

def customer_login(request):
    if request.user.is_authenticated:
        return redirect('menu')
    if request.method == 'POST':
        form = CustomerLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            next_url = request.GET.get('next', 'menu')
            return redirect(next_url)
        

    else:
        form = CustomerLoginForm()

    return render(request, 'registration/login.html', {'form': form})

def customer_logout(request):
    logout(request)
    messages.info(request, "Youv'e been logged out.")
    return redirect('menu')
