from django.shortcuts import render
from .models import Product
from django.shortcuts import redirect
from .models import Order, OrderItem, Product, Customer , Category , Address
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login, logout
from django.shortcuts import redirect
from .forms import CreateUserForm
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Sum, F

def store(request):
    category_id = request.GET.get('category')
    if category_id:
        products = Product.objects.filter(category_id=category_id)
    else:
        products = Product.objects.all()

    categories = Category.objects.all()
    return render(request, 'store/store.html', {
        'products': products,
        'categories': categories
    })


def add_to_cart(request, product_id):
    product = Product.objects.get(id=product_id)

    if request.user.is_authenticated:
        customer, created = Customer.objects.get_or_create(
            user=request.user,
            defaults={
                'first_name': request.user.first_name,
                'last_name': request.user.last_name,
                'email': request.user.email,
                'phone': '',
            }
        )
    else:
        return redirect('login') 

    order, created = Order.objects.get_or_create(
        customer=customer, 
        payment_status='P'
    )

    # ✅ THE FIX IS HERE 👇
    # We must save the product's current price into the OrderItem
    order_item, created = OrderItem.objects.get_or_create(
        order=order, 
        product=product,
        defaults={
            'quantity': 1,
            'unit_price': product.unit_price  # <--- THIS WAS MISSING!
        } 
    )

    if not created:
        order_item.quantity += 1
        order_item.save()

    return redirect('store')

def cart(request):
    if request.user.is_authenticated:
        # 1. Get Customer (Copy data from User if creating new)
        customer, created = Customer.objects.get_or_create(
            user=request.user,
            defaults={
                'first_name': request.user.first_name,
                'last_name': request.user.last_name,
                'email': request.user.email,
                'phone': '',
            }
        )

        # 2. Get the open order (Cart). We use 'P' (Pending) for the cart.
        order, created = Order.objects.get_or_create(
            customer=customer, 
            payment_status='P'
        )
        items = order.orderitem_set.all()
    else:
        items = []
        order = {'get_cart_total': 0, 'get_cart_items': 0}

    # 3. Calculate Totals
    total = sum([item.product.unit_price * item.quantity for item in items])
    total_items = sum([item.quantity for item in items])

    context = {'items': items, 'order': order, 'total': total, 'total_items': total_items}
    return render(request, 'store/cart.html', context)


def checkout(request):
    # 1. Check if user is logged in
    if not request.user.is_authenticated:
        return redirect('login')

    # 2. Get or Create Customer (Copying data from User)
    customer, created = Customer.objects.get_or_create(
        user=request.user,
        defaults={
            'first_name': request.user.first_name,
            'last_name': request.user.last_name,
            'email': request.user.email,
            'phone': '',
        }
    )

    # 3. Get the Pending Order (Cart)
    order, created = Order.objects.get_or_create(
        customer=customer, 
        payment_status='P'
    )
    
    items = order.orderitem_set.all()

    # 4. Calculate Totals
    total = sum([item.product.unit_price * item.quantity for item in items])
    total_items = sum([item.quantity for item in items])

    # 5. Handle "Place Order" Click (POST Request)
    if request.method == 'POST':
        # Get data from the HTML form inputs
        address_value = request.POST['address']
        city_value = request.POST['city']
        zipcode_value = request.POST['zipcode']

        # Save to Database using YOUR Model fields
        # Mapping: 'address' -> 'street', 'zipcode' -> 'zip'
        Address.objects.create(
            customer=customer,
            street=address_value,
            city=city_value,
            zip=zipcode_value
        )

        # Mark order as Complete ('C')
        order.payment_status = 'C'
        order.save()

        # Success! Go back to store
        return redirect('store')

    context = {'items': items, 'order': order, 'total': total, 'total_items': total_items}
    return render(request, 'store/checkout.html', context)


def order_history(request):
    if request.user.is_authenticated:
        customer = Customer.objects.get(user=request.user)
        orders = Order.objects.filter(customer=customer, complete=True)
    else:
        orders = []

    return render(request, 'store/order_history.html', {'orders': orders})

# SIGNUP VIEW
def signup(request):
    if request.method == 'POST':
        form = CreateUserForm(request.POST)
        if form.is_valid():
            user = form.save()
            
            # Create the Customer profile with the real data
            Customer.objects.create(
                user=user,
                email=user.email,
                first_name=user.first_name,
                last_name=user.last_name,
                phone=""  # We can add phone later
            )
            
            login(request, user)
            return redirect('store')
    else:
        form = CreateUserForm()
    return render(request, 'store/signup.html', {'form': form})
# LOGIN VIEW
def signin(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            if 'next' in request.POST:
                return redirect(request.POST.get('next'))
            return redirect('store')
    else:
        form = AuthenticationForm()
    return render(request, 'store/login.html', {'form': form})

# LOGOUT VIEW
def signout(request):
    logout(request)
    return redirect('store')

@staff_member_required
def admin_dashboard(request):
    # 1. Get all items from Completed Orders
    completed_items = OrderItem.objects.filter(order__payment_status='C')

    # 2. Calculate Totals
    total_revenue = sum([item.unit_price * item.quantity for item in completed_items])
    total_cost = sum([item.product.cost_price * item.quantity for item in completed_items])
    total_profit = total_revenue - total_cost
    
    total_orders = Order.objects.filter(payment_status='C').count()

    context = {
        'revenue': total_revenue,
        'cost': total_cost,
        'profit': total_profit,
        'orders_count': total_orders
    }
    return render(request, 'store/admin_dashboard.html', context)

