from django.contrib import admin
from django.db.models.aggregates import Count
from django.utils.html import format_html, urlencode
from django.urls import reverse
from .models import *

# 1. CUSTOMER CONFIGURATION
@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['first_name', 'last_name', 'email', 'phone', 'orders_count']
    list_per_page = 10
    search_fields = ['first_name__istartswith', 'last_name__istartswith']

    def orders_count(self, customer):
        url = (
            reverse('admin:store_order_changelist')
            + '?'
            + urlencode({'customer__id': str(customer.id)})
        )
        return format_html('<a href="{}">{} Orders</a>', url, customer.order_set.count())


# 2. PRODUCT CONFIGURATION
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    # ✅ Added 'delete_button' to the list
    list_display = ['thumbnail', 'title', 'unit_price', 'category_name', 'delete_button']
    list_editable = ['unit_price']
    list_filter = ['category']
    list_per_page = 10
    search_fields = ['title']

    def category_name(self, product):
        return product.category.name if product.category else "No Category"

    def thumbnail(self, instance):
        if instance.image:
            return format_html('<img src="{}" style="width: 50px; height: 50px; object-fit: cover; border-radius: 5px;" />', instance.image.url)
        return ""

    # ✅ NEW: Custom Delete Button Function
    def delete_button(self, obj):
        # This creates a URL to the default Django delete page
        delete_url = reverse('admin:store_product_delete', args=[obj.pk])
        
        # This renders a Red Button
        return format_html(
            '<a style="background-color: #dc3545; color: white; padding: 5px 10px; border-radius: 5px; text-decoration: none; font-weight: bold;" href="{}">Delete</a>',
            delete_url
        )
    
    # Label for the column header
    delete_button.short_description = 'Actions'

# 3. CATEGORY CONFIGURATION
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'products_count']

    def products_count(self, category):
        return category.product_set.count()


# 4. ORDER ITEM INLINE
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    autocomplete_fields = ['product']
    min_num = 1
    max_num = 10
    extra = 0


# 5. ORDER CONFIGURATION
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    # ✅ FIXED: Used 'place_at' instead of 'date_ordered'
    list_display = ['id', 'customer', 'payment_status', 'place_at_formatted', 'total_items']
    list_editable = ['payment_status']
    list_filter = ['payment_status', 'place_at']
    inlines = [OrderItemInline]
    
    def total_items(self, order):
        return order.orderitem_set.count()

    def place_at_formatted(self, order):
        return order.place_at.strftime('%b %d, %Y')


# 6. ADDRESS CONFIGURATION
# ✅ FIXED: Used 'Address' model and 'street' field
@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ['customer', 'street', 'city', 'zip']