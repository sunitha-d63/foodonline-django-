from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.views.decorators.http import require_POST
from decimal import Decimal
import random
import string

from .models import Restaurant, MenuItem, Order, OrderItem
from .forms import CheckoutForm

def generate_order_code(length: int = 8) -> str:
    """Generate a random alphanumeric order code."""
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))

def home(request):
    restaurants = Restaurant.objects.filter(is_active=True)
    return render(request, 'ordering/home.html', {'restaurants': restaurants})


def restaurant_menu(request, restaurant_id):
    restaurant = get_object_or_404(Restaurant, id=restaurant_id, is_active=True)
    categories = restaurant.categories.prefetch_related('menu_items').all()
    return render(request, 'ordering/restaurant_menu.html', {
        'restaurant': restaurant,
        'categories': categories
    })


def add_to_cart(request, item_id):
    menu_item = get_object_or_404(MenuItem, id=item_id, is_available=True)
    
    if 'cart' not in request.session:
        request.session['cart'] = {}
    
    cart = request.session['cart']
    item_id_str = str(item_id)
    
    if item_id_str in cart:
        cart[item_id_str]['quantity'] += 1
    else:
        cart[item_id_str] = {
            'name': menu_item.name,
            'price': str(menu_item.price),
            'quantity': 1,
            'image': menu_item.image.url if menu_item.image else '',
            'restaurant_id': menu_item.category.restaurant.id,
            'restaurant_name': menu_item.category.restaurant.name
        }
    
    request.session['cart'] = cart
    request.session.modified = True
    
    messages.success(request, f'{menu_item.name} added to cart.')
    return redirect('restaurant_menu', restaurant_id=menu_item.category.restaurant.id)


def view_cart(request):
    cart = request.session.get('cart', {})
    
    subtotal = sum(Decimal(item['price']) * int(item['quantity']) for item in cart.values())
    delivery_fee = Decimal('2.99')
    tax = subtotal * Decimal('0.08')
    grand_total = subtotal + delivery_fee + tax
    
    return render(request, 'ordering/cart.html', {
        'cart': cart,
        'total_price': subtotal,
        'delivery_fee': delivery_fee,
        'tax': tax,
        'grand_total': grand_total,
    })


@require_POST
def update_cart_item(request, item_id):
    cart = request.session.get('cart', {})
    item_id_str = str(item_id)
    
    if item_id_str in cart:
        quantity = int(request.POST.get('quantity', 1))
        if quantity > 0:
            cart[item_id_str]['quantity'] = quantity
        else:
            del cart[item_id_str]
        
        request.session['cart'] = cart
        request.session.modified = True
        messages.success(request, 'Cart updated successfully.')
    else:
        messages.error(request, 'Item not found in cart.')
    
    return redirect('view_cart')


@require_POST
def remove_cart_item(request, item_id):
    cart = request.session.get('cart', {})
    item_id_str = str(item_id)
    
    if item_id_str in cart:
        del cart[item_id_str]
        request.session['cart'] = cart
        request.session.modified = True
        messages.success(request, 'Item removed from cart.')
    else:
        messages.error(request, 'Item not found in cart.')
    
    return redirect('view_cart')


from django.contrib import messages
from decimal import Decimal
import random
import string
from .forms import CheckoutForm
from .models import Order, OrderItem

def generate_order_code(length=8):
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))

def checkout(request):
    cart = request.session.get('cart', {})

    # Calculate totals
    subtotal = sum(Decimal(item['price']) * int(item['quantity']) for item in cart.values())
    delivery_fee = Decimal('2.99')
    tax = subtotal * Decimal('0.08')
    grand_total = subtotal + delivery_fee + tax

    order_confirmed = False
    order_code = None

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order_code = generate_order_code()
            order = Order.objects.create(
                customer_name=f"{request.user.first_name} {request.user.last_name}",
                customer_email=request.user.email,
                customer_phone=form.cleaned_data['customer_phone'],
                delivery_address=form.cleaned_data['delivery_address'],
                special_instructions=form.cleaned_data['special_instructions'],
                payment_method=form.cleaned_data['payment_method'],
                total_amount=grand_total,
                order_code=order_code,
                restaurant_id=1
            )

            for item_id, item in cart.items():
                OrderItem.objects.create(
                    order=order,
                    menu_item_id=int(item_id),
                    quantity=int(item['quantity']),
                    price=Decimal(item['price'])
                )
            request.session['cart'] = {}
            request.session.modified = True

            messages.success(request, f"Order confirmed! Your order code is {order_code}.")
            order_confirmed = True
            form = CheckoutForm()
    else:
        form = CheckoutForm()

    context = {
        'form': form,
        'cart': cart,
        'subtotal': subtotal,
        'delivery_fee': delivery_fee,
        'tax': tax,
        'grand_total': grand_total,
        'order_confirmed': order_confirmed,
        'order_code': order_code,
    }
    return render(request, 'ordering/checkout.html', context)


def order_confirmation(request, order_code):
    order = get_object_or_404(Order, order_code=order_code)
    return render(request, 'ordering/order_confirmation.html', {'order': order})


def order_status(request):
    order_code = request.GET.get('order_code', '')
    order = None
    if order_code:
        try:
            order = Order.objects.get(order_code=order_code)
        except Order.DoesNotExist:
            messages.error(request, 'Order not found. Please check your order code.')
    return render(request, 'ordering/order_status.html', {'order': order, 'order_code': order_code})
