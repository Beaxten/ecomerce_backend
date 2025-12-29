from django.contrib import admin

# Register your models here.
from .models import Product,Contact,Orders,OrderUpdate,category,WebsiteSettings,User,Wishlist,Order,OrderItem

admin.site.register(Product)
admin.site.register(Contact)
admin.site.register(Orders)
admin.site.register(OrderUpdate)
admin.site.register(category)
admin.site.register(WebsiteSettings)
admin.site.register(User)
admin.site.register(Wishlist)
admin.site.register(Order)
admin.site.register(OrderItem)




