# serializers.py
from rest_framework import serializers
from .models import category, Product, WebsiteSettings, Contact, User, Wishlist, Order, OrderItem
from datetime import date
from django.contrib.auth.hashers import make_password
import pytz
from django.utils import timezone as django_timezone

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = category
        fields = ['id', 'category', 'image', ]

class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = [
            'product_id',
            'product_name',
            'category',
            'subcategory',
            'price',
            'desc',
            'image',
            'brand',
            'pub_date'
        ]
        read_only_fields = ['pub_date']
    
    def create(self, validated_data):
        validated_data['pub_date'] = date.today()
        return super().create(validated_data)

class WebsiteSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = WebsiteSettings
        fields = '__all__'

class ContactSerializer(serializers.ModelSerializer):
    class Meta:
        model = Contact
        fields = ['msg_id', 'name', 'email', 'phone', 'desc', 'date', 'time', 'created_at']
        read_only_fields = ['msg_id', 'created_at']


# ============================================
# AUTHENTICATION & ORDER SERIALIZERS
# ============================================

class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, min_length=6)
    
    class Meta:
        model = User
        fields = ['user_id', 'username', 'email', 'password', 'created_at', 'is_active']
        read_only_fields = ['user_id', 'created_at']
        extra_kwargs = {
            'password': {'write_only': True}
        }
    
    def create(self, validated_data):
        # Hash the password before saving
        validated_data['password'] = make_password(validated_data['password'])
        return super().create(validated_data)


class WishlistSerializer(serializers.ModelSerializer):
    product_details = ProductSerializer(source='product', read_only=True)
    product_id = serializers.IntegerField(write_only=True)
    
    class Meta:
        model = Wishlist
        fields = ['wishlist_id', 'user', 'product_id', 'product_details', 'quantity', 'added_at']
        read_only_fields = ['wishlist_id', 'added_at']


class OrderItemSerializer(serializers.ModelSerializer):
    product_details = serializers.SerializerMethodField()
    product_id = serializers.IntegerField(write_only=True, required=False)
    subtotal = serializers.SerializerMethodField()
    
    class Meta:
        model = OrderItem
        fields = ['order_item_id', 'product_id', 'product_details', 'quantity', 'price_at_purchase', 'subtotal']
        read_only_fields = ['order_item_id']
    
    def get_product_details(self, obj):
        """Return complete product details including category"""
        return {
            'product_id': obj.product.product_id,
            'product_name': obj.product.product_name,
            'category': obj.product.category,
            'brand': obj.product.brand,
            'image': obj.product.image.name if obj.product.image else None,
        }
    
    def get_subtotal(self, obj):
        """Calculate subtotal for this order item"""
        return obj.subtotal


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    user_details = serializers.SerializerMethodField()
    created_date = serializers.SerializerMethodField()
    created_time = serializers.SerializerMethodField()
    updated_date = serializers.SerializerMethodField()
    updated_time = serializers.SerializerMethodField()
    
    class Meta:
        model = Order
        fields = ['order_id', 'user', 'user_details', 'address', 'description', 'status', 
                  'total_amount', 'items', 'created_at', 'created_date', 'created_time',
                  'updated_at', 'updated_date', 'updated_time', 'date', 'time']
        read_only_fields = ['order_id', 'created_at', 'updated_at', 'total_amount', 'date', 'time']
    
    def get_user_details(self, obj):
        return {
            'user_id': obj.user.user_id,
            'username': obj.user.username,
            'email': obj.user.email
        }
    
    def get_created_date(self, obj):
        """Convert created_at to Karachi timezone and format date"""
        karachi_tz = pytz.timezone('Asia/Karachi')
        # Make sure the datetime is timezone-aware
        if django_timezone.is_naive(obj.created_at):
            created_at_aware = django_timezone.make_aware(obj.created_at, django_timezone.utc)
        else:
            created_at_aware = obj.created_at
        
        created_at_karachi = created_at_aware.astimezone(karachi_tz)
        return created_at_karachi.strftime('%d-%m-%Y')
    
    def get_created_time(self, obj):
        """Convert created_at to Karachi timezone and format time in 12-hour format"""
        karachi_tz = pytz.timezone('Asia/Karachi')
        # Make sure the datetime is timezone-aware
        if django_timezone.is_naive(obj.created_at):
            created_at_aware = django_timezone.make_aware(obj.created_at, django_timezone.utc)
        else:
            created_at_aware = obj.created_at
        
        created_at_karachi = created_at_aware.astimezone(karachi_tz)
        return created_at_karachi.strftime('%I:%M %p')
    
    def get_updated_date(self, obj):
        """Convert updated_at to Karachi timezone and format date"""
        karachi_tz = pytz.timezone('Asia/Karachi')
        # Make sure the datetime is timezone-aware
        if django_timezone.is_naive(obj.updated_at):
            updated_at_aware = django_timezone.make_aware(obj.updated_at, django_timezone.utc)
        else:
            updated_at_aware = obj.updated_at
        
        updated_at_karachi = updated_at_aware.astimezone(karachi_tz)
        return updated_at_karachi.strftime('%d-%m-%Y')
    
    def get_updated_time(self, obj):
        """Convert updated_at to Karachi timezone and format time in 12-hour format"""
        karachi_tz = pytz.timezone('Asia/Karachi')
        # Make sure the datetime is timezone-aware
        if django_timezone.is_naive(obj.updated_at):
            updated_at_aware = django_timezone.make_aware(obj.updated_at, django_timezone.utc)
        else:
            updated_at_aware = obj.updated_at
        
        updated_at_karachi = updated_at_aware.astimezone(karachi_tz)
        return updated_at_karachi.strftime('%I:%M %p')