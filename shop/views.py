from django.shortcuts import render 
from django.http import HttpResponse
from .models import Product, Contact, Orders, OrderUpdate, category, WebsiteSettings, User, Wishlist, Order, OrderItem
from math import ceil
import json
from django.http import JsonResponse
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status,viewsets
from .serializers import (CategorySerializer, ProductSerializer, WebsiteSettingsSerializer, 
                          ContactSerializer, UserSerializer, WishlistSerializer, 
                          OrderSerializer, OrderItemSerializer)
from datetime import date
from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from django.utils import timezone
import pytz
from django.contrib.auth.hashers import check_password
from django.db.models import Sum, F
from decimal import Decimal
from math import ceil
import json
from django.http import JsonResponse
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status,viewsets
from .serializers import CategorySerializer, ProductSerializer , WebsiteSettingsSerializer , ContactSerializer
from datetime import date
from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from django.utils import timezone
import pytz



def index(request):
    allProds = []
    cats = Product.objects.values_list('category', flat=True).distinct()
    
    for cat in cats:
        prod = Product.objects.filter(category=cat)
        n = prod.count()
        nSlides = n // 4 + ceil((n / 4) - (n // 4))
        allProds.append([prod, range(1, nSlides), nSlides])
    
    params = {'allProds': allProds}
    return render(request, 'shop/index.html', params)


def about(request):
    return render(request, 'shop/about.html')


def contact(request):
    if request.method == "POST":
        name = request.POST.get('name', '')
        email = request.POST.get('email', '')
        phone = request.POST.get('phone', '')
        desc = request.POST.get('desc', '')
        
        # Get current time in Karachi timezone
        karachi_tz = pytz.timezone('Asia/Karachi')
        now = timezone.now().astimezone(karachi_tz)
        date = now.strftime('%d-%m-%Y')
        time = now.strftime('%I:%M %p')
        
        contact = Contact(
            name=name, 
            email=email, 
            phone=phone, 
            desc=desc,
            date=date,
            time=time
        )
        contact.save()
        
    return render(request, 'shop/contact.html')


def tracker(request):
    if request.method == "POST":
        orderId = request.POST.get('orderId', '')
        email = request.POST.get('email', '')
        try:
            order = Orders.objects.filter(order_id=orderId, email=email)
            if len(order) > 0:
                update = OrderUpdate.objects.filter(order_id=orderId)
                updates = []
                for item in update:
                    updates.append({'text': item.update_desc, 'time': item.timestamp})
                    response = json.dumps(updates, default=str)
                return HttpResponse(response)
            else:
                return HttpResponse('{}')
        except Exception as e:
            return HttpResponse('{}')

    return render(request, 'shop/tracker.html')


def search(request):
    return render(request, 'shop/search.html')


def productView(request, myid):
    # ✅ FIXED: Use product_id instead of id
    product = Product.objects.filter(product_id=myid)
    print(product)
    return render(request, "shop/prodView.html", {'product': product[0]})


def checkout(request):
    if request.method == "POST":
        items_json = request.POST.get('itemsJson', '')
        name = request.POST.get('name', '')
        email = request.POST.get('email', '')
        address = request.POST.get('address1', '') + " " + request.POST.get('address2', '')
        city = request.POST.get('city', '')
        state = request.POST.get('state', '')
        zip_code = request.POST.get('zip_code', '')
        phone = request.POST.get('phone', '')
        order = Orders(items_json=items_json, name=name, email=email, address=address, city=city,
                       state=state, zip_code=zip_code, phone=phone)
        order.save()
        update = OrderUpdate(order_id=order.order_id, update_desc="The order has been placed")
        update.save()
        thank = True
        id = order.order_id
        return render(request, 'shop/checkout.html', {'thank': thank, 'id': id})
    return render(request, 'shop/checkout.html')


# API for mobile app
def all_products_api(request):
    data = {}

    # Get distinct categories
    cats = Product.objects.values_list('category', flat=True).distinct()

    for cat in cats:
        products = Product.objects.filter(category=cat).values(
            'product_id', 'product_name', 'price', 'image', 'brand', 'desc'
        )

        data[cat] = [
            {
                "id": p['product_id'],
                "title": p['product_name'],
                "price": p['price'],
                "image": p['image'] if p['image'] else "",
                "brand": p['brand'],
                "description": p['desc']
            }
            for p in products
        ]

    return JsonResponse(data, safe=False)


def categories_api(request):   
    data = {}
    cats = category.objects.values_list('category', flat=True).distinct()
    for cat in cats:
        products = category.objects.filter(category=cat).values(
            'image'
        )
        data[cat] = [
            {   
                "image": p['image'] if p['image'] else "",      
            }
            for p in products
        ]

    return JsonResponse(data, safe=False)

@api_view(['POST'])
def create_category(request):
    serializer = CategorySerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
def create_product(request):
    serializer = ProductSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['PUT', 'PATCH'])
def edit_product(request, product_id):
    try:
        product = Product.objects.get(product_id=product_id)
    except Product.DoesNotExist:
        return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)

    data = request.data.copy()
    data['pub_date'] = date.today()  # optional, update date if needed

    serializer = ProductSerializer(product, data=data, partial=True)  # partial=True allows partial update
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['DELETE'])
def delete_product(request):
    """
    Delete a single product by id or multiple products by category.
    Query params: ?product_id=1 or ?category=Shirts
    """
    product_id = request.query_params.get('product_id')
    category1 = request.query_params.get('category')

    try:
        if product_id:
            product = Product.objects.get(product_id=product_id)
            product.delete()
            return Response({'message': 'Product deleted successfully'}, status=status.HTTP_200_OK)
        elif category1:
            products = Product.objects.filter(category=category1)
            cat = category.objects.filter(category=category1)
            cat.delete()
            count = products.count()
            products.delete()
            return Response({'message': f'{count} product(s) deleted in category "{category1}"'}, status=status.HTTP_200_OK)
        else:
            return Response({'error': 'Please provide product_id or category'}, status=status.HTTP_400_BAD_REQUEST)
    except Product.DoesNotExist:
        return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)
    

@api_view(['GET', 'PUT'])
@parser_classes([MultiPartParser, FormParser, JSONParser])
def website_settings_api(request):
    """
    GET: Fetch website settings
    PUT: Update website settings (supports multipart for image upload)
    """
    settings = WebsiteSettings.objects.first()

    # GET - Fetch existing settings
    if request.method == 'GET':
        if not settings:
            # Return empty object if no settings exist yet
            return Response({}, status=status.HTTP_200_OK)
        
        serializer = WebsiteSettingsSerializer(settings)
        return Response(serializer.data, status=status.HTTP_200_OK)

    # PUT - Update settings
    if request.method == 'PUT':
        # If no settings exist, create new one
        if not settings:
            serializer = WebsiteSettingsSerializer(data=request.data)
        else:
            # Update existing settings
            serializer = WebsiteSettingsSerializer(
                settings, 
                data=request.data, 
                partial=True  # Allow partial updates
            )
        
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        
        return Response(
            serializer.errors, 
            status=status.HTTP_400_BAD_REQUEST
        )
# ... existing code ...

@api_view(['GET'])
def product_detail_api(request, product_id):
    try:
        product = Product.objects.get(product_id=product_id)
        serializer = ProductSerializer(product)
        return Response(serializer.data, status=status.HTTP_200_OK)
    except Product.DoesNotExist:
        return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['GET'])
def api_categories(request):
    """
    Return a list of all categories with their images.
    One entry per unique category name.
    """
    # Assuming 'category' model stores unique category entries or we pick one image per category name
    # The current model 'category' seems to be a list of categories?
    # Let's just return all 'category' objects.
    cats = category.objects.all()
    serializer = CategorySerializer(cats, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)




@api_view(['GET', 'POST'])
def contact_api(request):
    if request.method == 'GET':
        # Get all messages ordered by most recent first
        contacts = Contact.objects.all().order_by('-created_at')
        serializer = ContactSerializer(contacts, many=True)
        
        # Group by user email (or you can return as flat list)
        grouped_messages = {}
        for contact in serializer.data:
            email = contact['email']
            if email not in grouped_messages:
                grouped_messages[email] = []
            grouped_messages[email].append(contact)
        
        return Response(grouped_messages, status=status.HTTP_200_OK)
    
    elif request.method == 'POST':
        data = request.data.copy()
        
        # Get current time in Karachi timezone
        karachi_tz = pytz.timezone('Asia/Karachi')
        now = timezone.now().astimezone(karachi_tz)
        data['date'] = now.strftime('%d-%m-%Y')
        data['time'] = now.strftime('%I:%M %p')
        
        serializer = ContactSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET', 'PUT', 'DELETE'])
def contact_detail(request, pk):
    try:
        contact = Contact.objects.get(pk=pk)
    except Contact.DoesNotExist:
        return Response({'error': 'Contact not found'}, status=status.HTTP_404_NOT_FOUND)
    
    if request.method == 'GET':
        serializer = ContactSerializer(contact)
        return Response(serializer.data)
    
    elif request.method == 'PUT':
        serializer = ContactSerializer(contact, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    elif request.method == 'DELETE':
        contact.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


# ============================================
# AUTHENTICATION APIs
# ============================================

@api_view(['POST'])
def signup_api(request):
    """
    User registration endpoint
    Expected: username, email, password
    """
    serializer = UserSerializer(data=request.data)
    if serializer.is_valid():
        # Check if email already exists
        if User.objects.filter(email=request.data.get('email')).exists():
            return Response({'error': 'Email already registered'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if username already exists
        if User.objects.filter(username=request.data.get('username')).exists():
            return Response({'error': 'Username already taken'}, status=status.HTTP_400_BAD_REQUEST)
        
        user = serializer.save()
        
        # Return user data without password
        response_data = {
            'user_id': user.user_id,
            'username': user.username,
            'email': user.email,
            'created_at': user.created_at,
            'message': 'User registered successfully'
        }
        return Response(response_data, status=status.HTTP_201_CREATED)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
def login_api(request):
    """
    User login endpoint
    Expected: email, password
    Returns: user data if credentials are valid
    """
    email = request.data.get('email')
    password = request.data.get('password')
    
    if not email or not password:
        return Response({'error': 'Email and password are required'}, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        user = User.objects.get(email=email)
        
        # Check if user is active
        if not user.is_active:
            return Response({'error': 'Account is deactivated'}, status=status.HTTP_403_FORBIDDEN)
        
        # Verify password
        if check_password(password, user.password):
            response_data = {
                'user_id': user.user_id,
                'username': user.username,
                'email': user.email,
                'created_at': user.created_at,
                'message': 'Login successful'
            }
            return Response(response_data, status=status.HTTP_200_OK)
        else:
            return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)
    
    except User.DoesNotExist:
        return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)


@api_view(['GET'])
def check_auth_api(request):
    """
    Check if user is authenticated
    Query param: user_id
    """
    user_id = request.query_params.get('user_id')
    
    if not user_id:
        return Response({'authenticated': False}, status=status.HTTP_200_OK)
    
    try:
        user = User.objects.get(user_id=user_id, is_active=True)
        return Response({
            'authenticated': True,
            'user': {
                'user_id': user.user_id,
                'username': user.username,
                'email': user.email
            }
        }, status=status.HTTP_200_OK)
    except User.DoesNotExist:
        return Response({'authenticated': False}, status=status.HTTP_200_OK)


# ============================================
# WISHLIST APIs
# ============================================

@api_view(['GET', 'POST'])
def wishlist_api(request):
    """
    GET: Fetch user's wishlist (query param: user_id)
    POST: Add product to wishlist (body: user_id, product_id, quantity)
    """
    if request.method == 'GET':
        user_id = request.query_params.get('user_id')
        
        if not user_id:
            return Response({'error': 'user_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            user = User.objects.get(user_id=user_id)
            wishlist_items = Wishlist.objects.filter(user=user)
            serializer = WishlistSerializer(wishlist_items, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
    
    elif request.method == 'POST':
        user_id = request.data.get('user_id')
        product_id = request.data.get('product_id')
        quantity = request.data.get('quantity', 1)
        
        if not user_id or not product_id:
            return Response({'error': 'user_id and product_id are required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            user = User.objects.get(user_id=user_id)
            product = Product.objects.get(product_id=product_id)
            
            # Check if already in wishlist
            wishlist_item, created = Wishlist.objects.get_or_create(
                user=user, 
                product=product,
                defaults={'quantity': quantity}
            )
            
            if not created:
                # Update quantity if already exists
                wishlist_item.quantity += int(quantity)
                wishlist_item.save()
                return Response({'message': 'Product quantity updated in wishlist'}, status=status.HTTP_200_OK)
            
            serializer = WishlistSerializer(wishlist_item)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
        except Product.DoesNotExist:
            return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['PUT'])
def wishlist_update_quantity_api(request, wishlist_id):
    """
    Update quantity of wishlist item
    Body: quantity
    """
    try:
        wishlist_item = Wishlist.objects.get(wishlist_id=wishlist_id)
        quantity = request.data.get('quantity')
        
        if quantity is None:
            return Response({'error': 'quantity is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        quantity = int(quantity)
        if quantity < 1:
            return Response({'error': 'quantity must be at least 1'}, status=status.HTTP_400_BAD_REQUEST)
        
        wishlist_item.quantity = quantity
        wishlist_item.save()
        
        serializer = WishlistSerializer(wishlist_item)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    except Wishlist.DoesNotExist:
        return Response({'error': 'Wishlist item not found'}, status=status.HTTP_404_NOT_FOUND)
    except ValueError:
        return Response({'error': 'Invalid quantity value'}, status=status.HTTP_400_BAD_REQUEST)

@api_view(['DELETE'])
def wishlist_remove_api(request, wishlist_id):
    """
    Remove item from wishlist
    """
    try:
        wishlist_item = Wishlist.objects.get(wishlist_id=wishlist_id)
        wishlist_item.delete()
        return Response({'message': 'Item removed from wishlist'}, status=status.HTTP_200_OK)
    except Wishlist.DoesNotExist:
        return Response({'error': 'Wishlist item not found'}, status=status.HTTP_404_NOT_FOUND)


# ============================================
# CHECKOUT & ORDER APIs
# ============================================

@api_view(['POST'])
def checkout_create_api(request):
    """
    Create order from wishlist items
    Expected: user_id, address, description (optional)
    """
    user_id = request.data.get('user_id')
    address = request.data.get('address')
    description = request.data.get('description', '')
    
    if not user_id or not address:
        return Response({'error': 'user_id and address are required'}, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        user = User.objects.get(user_id=user_id)
        
        # Get user's wishlist items
        wishlist_items = Wishlist.objects.filter(user=user)
        
        if not wishlist_items.exists():
            return Response({'error': 'Wishlist is empty'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Calculate total amount with quantities
        total_amount = Decimal('0.00')
        for item in wishlist_items:
            total_amount += Decimal(str(item.product.price)) * item.quantity
        
        # Get current time in Karachi timezone
        karachi_tz = pytz.timezone('Asia/Karachi')
        now = timezone.now().astimezone(karachi_tz)
        formatted_date = now.strftime('%d-%m-%Y')
        formatted_time = now.strftime('%I:%M %p')
        
        # Create order with formatted date and time
        order = Order.objects.create(
            user=user,
            address=address,
            description=description,
            total_amount=total_amount,
            status='pending',
            date=formatted_date,  # Save formatted date
            time=formatted_time   # Save formatted time
        )
        
        # Create order items from wishlist with quantities
        for wishlist_item in wishlist_items:
            OrderItem.objects.create(
                order=order,
                product=wishlist_item.product,
                quantity=wishlist_item.quantity,
                price_at_purchase=Decimal(str(wishlist_item.product.price))
            )
        
        # Clear wishlist after order creation
        wishlist_items.delete()
        
        # Return order details
        serializer = OrderSerializer(order)
        response_data = serializer.data
        
        # Add additional formatted fields for immediate use
        response_data['order_date'] = formatted_date
        response_data['order_time'] = formatted_time
        
        return Response(response_data, status=status.HTTP_201_CREATED)
    
    except User.DoesNotExist:
        return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)




@api_view(['GET'])
def orders_history_api(request):
    """
    Get user's order history
    Query param: user_id
    """
    user_id = request.query_params.get('user_id')
    
    if not user_id:
        return Response({'error': 'user_id is required'}, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        user = User.objects.get(user_id=user_id)
        orders = Order.objects.filter(user=user).prefetch_related('items__product')
        serializer = OrderSerializer(orders, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    except User.DoesNotExist:
        return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
    

# for mobile configuration

@api_view(['GET'])
def admin_orders_history_api(request):
    """
    Admin API:
    Fetch all orders of all users
    """
    orders = (
        Order.objects
        .select_related('user')
        .prefetch_related('items__product')
        .order_by('-created_at')
    )

    serializer = OrderSerializer(orders, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['PATCH'])
def update_order_status_api(request, order_id):
    """
    Update order status
    Body: { "status": "completed" or "cancelled" }
    """
    try:
        order = Order.objects.get(order_id=order_id)
        new_status = request.data.get('status')
        
        # Validate status
        valid_statuses = ['pending', 'processing', 'shipped', 'completed', 'cancelled']
        if new_status not in valid_statuses:
            return Response(
                {'error': 'Invalid status. Must be one of: ' + ', '.join(valid_statuses)},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Update status
        order.status = new_status
        order.save()
        
        # Return updated order with Karachi timezone
        serializer = OrderSerializer(order)
        response_data = serializer.data
        
        # Add Karachi timezone formatted date and time for update
        karachi_tz = pytz.timezone('Asia/Karachi')
        now = timezone.now().astimezone(karachi_tz)
        response_data['status_updated_date'] = now.strftime('%d-%m-%Y')
        response_data['status_updated_time'] = now.strftime('%I:%M %p')
        
        return Response(response_data, status=status.HTTP_200_OK)
        
    except Order.DoesNotExist:
        return Response({'error': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)

# ============================================
# TEMPLATE RENDERING VIEWS
# ============================================

def login_page(request):
    return render(request, 'shop/login.html')


def signup_page(request):
    return render(request, 'shop/signup.html')


def checkout_page(request):
    return render(request, 'shop/checkout.html')


def orders_page(request):
    return render(request, 'shop/orders.html')
