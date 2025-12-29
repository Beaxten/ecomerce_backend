from django.db import models
from PIL import Image
from io import BytesIO
from django.core.files.uploadedfile import InMemoryUploadedFile
import sys
from django.db.models.signals import post_delete, pre_save
from django.dispatch import receiver
import os
from django.utils import timezone

class Product(models.Model):
    product_id = models.AutoField(primary_key=True)
    product_name = models.CharField(max_length=50)
    category = models.CharField(max_length=50, default="")
    subcategory = models.CharField(max_length=50, default="")
    price = models.DecimalField(
    max_digits=10,
    decimal_places=2,
    default=0.00
)
    desc = models.CharField(max_length=1200)
    pub_date = models.DateField()
    image = models.ImageField(upload_to="shop/images", default="")
    brand = models.CharField(max_length=50, default="")

    def save(self, *args, **kwargs):
        # Only optimize if there's an image and it's being uploaded/changed
        if self.image:
            try:
                # Open the uploaded image
                img = Image.open(self.image)
                
                # Convert RGBA to RGB if necessary (for PNG with transparency)
                if img.mode in ('RGBA', 'LA', 'P'):
                    # Create white background
                    background = Image.new('RGB', img.size, (255, 255, 255))
                    if img.mode == 'P':
                        img = img.convert('RGBA')
                    background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                    img = background
                
                # Convert to RGB if not already
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                
                # Calculate new dimensions maintaining aspect ratio
                max_size = (800, 800)
                img.thumbnail(max_size, Image.Resampling.LANCZOS)
                
                # Save to BytesIO object
                output = BytesIO()
                img.save(output, format='JPEG', quality=85, optimize=True)
                output.seek(0)
                
                # Replace the image file with optimized version
                self.image = InMemoryUploadedFile(
                    output,
                    'ImageField',
                    f"{self.image.name.split('.')[0]}.jpg",
                    'image/jpeg',
                    sys.getsizeof(output),
                    None
                )
            except Exception as e:
                # If optimization fails, continue with original image
                print(f"Product image optimization failed: {e}")
                pass
        
        # Call the parent save method
        super().save(*args, **kwargs)

    def __str__(self):
        return self.product_name



class Contact(models.Model):
    msg_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=50)
    email = models.CharField(max_length=70, default="")
    phone = models.CharField(max_length=70, default="")
    desc = models.CharField(max_length=500, default="")
    date = models.CharField(max_length=20, default="")  # Changed to CharField
    time = models.CharField(max_length=20, default="")  # Changed to CharField
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ['-created_at']


class Orders(models.Model):
    order_id = models.AutoField(primary_key=True)
    items_json = models.CharField(max_length=5000)
    name = models.CharField(max_length=90)
    email = models.CharField(max_length=111)
    address = models.CharField(max_length=111)
    city = models.CharField(max_length=111)
    state = models.CharField(max_length=111)
    zip_code = models.CharField(max_length=111)
    phone = models.CharField(max_length=111, default="")


class OrderUpdate(models.Model):
    update_id = models.AutoField(primary_key=True)
    order_id = models.IntegerField(default="")
    update_desc = models.CharField(max_length=5000)
    timestamp = models.DateField(auto_now_add=True)

    def __str__(self):
        return self.update_desc[0:7] + "..."


class category(models.Model):
    image = models.ImageField(upload_to="shop/category/icon", default="")
    category = models.CharField(max_length=50, default="")

    def save(self, *args, **kwargs):
        # Only optimize if there's an image
        if self.image:
            try:
                img = Image.open(self.image)
                
                # Detect original format
                original_format = img.format if img.format else 'JPEG'
                file_extension = self.image.name.split('.')[-1].lower()
                
                # Determine if it's PNG
                is_png = original_format == 'PNG' or file_extension == 'png'
                
                if is_png:
                    # Keep PNG with transparency
                    if img.mode not in ('RGBA', 'LA', 'P'):
                        img = img.convert('RGBA')
                    
                    # Smaller size for category icons
                    max_size = (400, 400)
                    img.thumbnail(max_size, Image.Resampling.LANCZOS)
                    
                    output = BytesIO()
                    img.save(output, format='PNG', optimize=True)
                    output.seek(0)
                    
                    self.image = InMemoryUploadedFile(
                        output,
                        'ImageField',
                        f"{self.image.name.split('.')[0]}.png",
                        'image/png',
                        sys.getsizeof(output),
                        None
                    )
                else:
                    # Convert to JPEG for other formats
                    if img.mode in ('RGBA', 'LA', 'P'):
                        background = Image.new('RGB', img.size, (255, 255, 255))
                        if img.mode == 'P':
                            img = img.convert('RGBA')
                        background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                        img = background
                    
                    if img.mode != 'RGB':
                        img = img.convert('RGB')
                    
                    max_size = (400, 400)
                    img.thumbnail(max_size, Image.Resampling.LANCZOS)
                    
                    output = BytesIO()
                    img.save(output, format='JPEG', quality=85, optimize=True)
                    output.seek(0)
                    
                    self.image = InMemoryUploadedFile(
                        output,
                        'ImageField',
                        f"{self.image.name.split('.')[0]}.jpg",
                        'image/jpeg',
                        sys.getsizeof(output),
                        None
                    )
            except Exception as e:
                print(f"Category image optimization failed: {e}")
                pass
        
        super().save(*args, **kwargs)

    def __str__(self):
        return self.category


class WebsiteSettings(models.Model):
    website_title = models.CharField(max_length=200)
    background_image = models.ImageField(upload_to='website/', blank=True, null=True)
    about = models.TextField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    map_location = models.CharField(max_length=255, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        # Optimize background image if exists
        if self.background_image:
            try:
                img = Image.open(self.background_image)
                
                if img.mode in ('RGBA', 'LA', 'P'):
                    background = Image.new('RGB', img.size, (255, 255, 255))
                    if img.mode == 'P':
                        img = img.convert('RGBA')
                    background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                    img = background
                
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                
                # Larger size for background images
                max_size = (1920, 1080)
                img.thumbnail(max_size, Image.Resampling.LANCZOS)
                
                output = BytesIO()
                img.save(output, format='JPEG', quality=90, optimize=True)
                output.seek(0)
                
                self.background_image = InMemoryUploadedFile(
                    output,
                    'ImageField',
                    f"{self.background_image.name.split('.')[0]}.jpg",
                    'image/jpeg',
                    sys.getsizeof(output),
                    None
                )
            except Exception as e:
                print(f"Background image optimization failed: {e}")
                pass
        
        super().save(*args, **kwargs)

    def __str__(self):
        return self.website_title


# ============================================
# USER AUTHENTICATION & ORDER MODELS
# ============================================

class User(models.Model):
    user_id = models.AutoField(primary_key=True)
    username = models.CharField(max_length=50, unique=True)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=255)  # Will store hashed password
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.username

    class Meta:
        ordering = ['-created_at']


class Wishlist(models.Model):
    wishlist_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='wishlist_items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)  # Quantity of product in wishlist
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'product')  # Prevent duplicate wishlist entries
        ordering = ['-added_at']

    def __str__(self):
        return f"{self.user.username} - {self.product.product_name}"


class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('shipped', 'Shipped'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    order_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    address = models.TextField()
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    date = models.CharField(max_length=20, default="")  # Changed to CharField
    time = models.CharField(max_length=20, default="")  # Changed to CharField

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Order #{self.order_id} - {self.user.username}"


class OrderItem(models.Model):
    order_item_id = models.AutoField(primary_key=True)
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)
    price_at_purchase = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.product.product_name} x {self.quantity}"

    @property
    def subtotal(self):
        return self.quantity * self.price_at_purchase


# ============================================
# SIGNALS FOR AUTOMATIC IMAGE FILE DELETION
# ============================================

# Product Image Deletion Signals
@receiver(post_delete, sender=Product)
def delete_product_image_on_delete(sender, instance, **kwargs):
    """Delete product image file when product is deleted"""
    if instance.image:
        if os.path.isfile(instance.image.path):
            os.remove(instance.image.path)


@receiver(pre_save, sender=Product)
def delete_old_product_image_on_update(sender, instance, **kwargs):
    """Delete old product image when updating with new image"""
    if not instance.pk:
        return False
    
    try:
        old_product = Product.objects.get(pk=instance.pk)
        old_image = old_product.image
    except Product.DoesNotExist:
        return False
    
    new_image = instance.image
    if old_image and old_image != new_image:
        if os.path.isfile(old_image.path):
            os.remove(old_image.path)


# Category Image Deletion Signals
@receiver(post_delete, sender=category)
def delete_category_image_on_delete(sender, instance, **kwargs):
    """Delete category image file when category is deleted"""
    if instance.image:
        if os.path.isfile(instance.image.path):
            os.remove(instance.image.path)


@receiver(pre_save, sender=category)
def delete_old_category_image_on_update(sender, instance, **kwargs):
    """Delete old category image when updating with new image"""
    if not instance.pk:
        return False
    
    try:
        old_category = category.objects.get(pk=instance.pk)
        old_image = old_category.image
    except category.DoesNotExist:
        return False
    
    new_image = instance.image
    if old_image and old_image != new_image:
        if os.path.isfile(old_image.path):
            os.remove(old_image.path)


# WebsiteSettings Image Deletion Signals
@receiver(post_delete, sender=WebsiteSettings)
def delete_website_background_on_delete(sender, instance, **kwargs):
    """Delete website background image when settings deleted"""
    if instance.background_image:
        if os.path.isfile(instance.background_image.path):
            os.remove(instance.background_image.path)


@receiver(pre_save, sender=WebsiteSettings)
def delete_old_website_background_on_update(sender, instance, **kwargs):
    """Delete old background image when updating with new image"""
    if not instance.pk:
        return False
    
    try:
        old_settings = WebsiteSettings.objects.get(pk=instance.pk)
        old_image = old_settings.background_image
    except WebsiteSettings.DoesNotExist:
        return False
    
    new_image = instance.background_image
    if old_image and old_image != new_image:
        if os.path.isfile(old_image.path):
            os.remove(old_image.path)