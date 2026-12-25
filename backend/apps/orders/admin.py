from django.contrib import admin, messages
from django.utils.translation import gettext, gettext_lazy as _
from rest_framework.exceptions import ValidationError
from .models import Order, OrderItem, OrderStatusEvent, Payment
from .services import advance_order, cancel_order


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    fields = ('product', 'product_name', 'unit_price', 'quantity')
    readonly_fields = fields
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 0
    fields = ('status', 'amount', 'card_last4', 'created_at')
    readonly_fields = fields
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


class OrderStatusEventInline(admin.TabularInline):
    model = OrderStatusEvent
    extra = 0
    fields = ('status', 'created_at', 'changed_by')
    readonly_fields = fields
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'status', 'payment_method', 'payment_status', 'created_at', 'total')
    list_filter = ('status', 'payment_method', 'payment_status', 'created_at')
    search_fields = ('user__username', 'full_name')
    readonly_fields = ('user', 'status', 'payment_method', 'payment_status', 'full_name', 'address',
                       'city', 'postal_code', 'country', 'created_at', 'cancelled_at', 'total')
    inlines = [OrderItemInline, PaymentInline, OrderStatusEventInline]
    actions = ['mark_processing', 'mark_shipped', 'mark_delivered', 'cancel_and_restore_stock']

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def apply_to_each(self, request, orders, service, *args):
        """Call the service for each order, so that one refused order does not stop the others."""
        done = 0
        for order in orders:
            try:
                service(order, *args)
                done += 1
            except ValidationError as error:
                self.message_user(request, f'{order}: {error.detail["detail"]}', messages.ERROR)
        if done:
            self.message_user(request, gettext('Orders updated: %(count)d.') % {'count': done}, messages.SUCCESS)

    @admin.action(permissions=['change'], description=_('Mark as processing'))
    def mark_processing(self, request, queryset):
        self.apply_to_each(request, queryset, advance_order, Order.Status.PROCESSING, request.user)

    @admin.action(permissions=['change'], description=_('Mark as shipped'))
    def mark_shipped(self, request, queryset):
        self.apply_to_each(request, queryset, advance_order, Order.Status.SHIPPED, request.user)

    @admin.action(permissions=['change'], description=_('Mark as delivered'))
    def mark_delivered(self, request, queryset):
        self.apply_to_each(request, queryset, advance_order, Order.Status.DELIVERED, request.user)

    @admin.action(permissions=['change'], description=_('Cancel and return the items to stock'))
    def cancel_and_restore_stock(self, request, queryset):
        self.apply_to_each(request, queryset, cancel_order, request.user)
