from django.contrib import admin
from .models import Restaurant, Category, MenuItem, Order, OrderItem

@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    list_display = ['name', 'address', 'phone', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name', 'address']

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'restaurant']
    list_filter = ['restaurant']
    search_fields = ['name']

@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price', 'is_available']
    list_filter = ['category__restaurant', 'is_available']
    search_fields = ['name']

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['order_code', 'customer_name', 'restaurant', 'status', 'total_amount', 'created_at']
    list_filter = ['status', 'restaurant', 'created_at']
    search_fields = ['order_code', 'customer_name', 'customer_email']
    readonly_fields = ['created_at', 'updated_at']
    inlines = [OrderItemInline]