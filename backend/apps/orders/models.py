from django.db import models
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator
import uuid

User = get_user_model()


class Order(models.Model):
    """Order model"""
    
    ORDER_STATUS = [
        ('pending', _('Pending')),
        ('processing', _('Processing')),
        ('shipped', _('Shipped')),
        ('delivered', _('Delivered')),
        ('cancelled', _('Cancelled')),
        ('refunded', _('Refunded')),
    ]
    
    # Order identification
    order_number = models.CharField(_('order number'), max_length=50, unique=True, blank=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    
    # Order status and tracking
    status = models.CharField(_('status'), max_length=20, choices=ORDER_STATUS, default='pending')
    tracking_number = models.CharField(_('tracking number'), max_length=100, blank=True)
    
    # Pricing
    subtotal = models.DecimalField(_('subtotal'), max_digits=10, decimal_places=2, default=0)
    tax_amount = models.DecimalField(_('tax amount'), max_digits=10, decimal_places=2, default=0)
    shipping_amount = models.DecimalField(_('shipping amount'), max_digits=10, decimal_places=2, default=0)
    discount_amount = models.DecimalField(_('discount amount'), max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField(_('total'), max_digits=10, decimal_places=2, default=0)
    
    # Shipping information
    shipping_first_name = models.CharField(_('shipping first name'), max_length=150)
    shipping_last_name = models.CharField(_('shipping last name'), max_length=150)
    shipping_company = models.CharField(_('shipping company'), max_length=255, blank=True)
    shipping_address_line_1 = models.CharField(_('shipping address line 1'), max_length=255)
    shipping_address_line_2 = models.CharField(_('shipping address line 2'), max_length=255, blank=True)
    shipping_city = models.CharField(_('shipping city'), max_length=100)
    shipping_state = models.CharField(_('shipping state'), max_length=100)
    shipping_postal_code = models.CharField(_('shipping postal code'), max_length=20)
    shipping_country = models.CharField(_('shipping country'), max_length=100)
    shipping_phone = models.CharField(_('shipping phone'), max_length=20, blank=True)
    
    # Billing information
    billing_first_name = models.CharField(_('billing first name'), max_length=150)
    billing_last_name = models.CharField(_('billing last name'), max_length=150)
    billing_company = models.CharField(_('billing company'), max_length=255, blank=True)
    billing_address_line_1 = models.CharField(_('billing address line 1'), max_length=255)
    billing_address_line_2 = models.CharField(_('billing address line 2'), max_length=255, blank=True)
    billing_city = models.CharField(_('billing city'), max_length=100)
    billing_state = models.CharField(_('billing state'), max_length=100)
    billing_postal_code = models.CharField(_('billing postal code'), max_length=20)
    billing_country = models.CharField(_('billing country'), max_length=100)
    billing_phone = models.CharField(_('billing phone'), max_length=20, blank=True)
    
    # Additional information
    notes = models.TextField(_('notes'), blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    shipped_at = models.DateTimeField(_('shipped at'), null=True, blank=True)
    delivered_at = models.DateTimeField(_('delivered at'), null=True, blank=True)
    
    class Meta:
        verbose_name = _('Order')
        verbose_name_plural = _('Orders')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['order_number']),
            models.Index(fields=['user', 'status']),
            models.Index(fields=['status', 'created_at']),
        ]
    
    def __str__(self):
        return f"Order {self.order_number}"
    
    def save(self, *args, **kwargs):
        if not self.order_number:
            self.order_number = f"ORD-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)
    
    @property
    def shipping_full_name(self):
        return f"{self.shipping_first_name} {self.shipping_last_name}".strip()
    
    @property
    def billing_full_name(self):
        return f"{self.billing_first_name} {self.billing_last_name}".strip()
    
    @property
    def shipping_full_address(self):
        address_parts = [
            self.shipping_address_line_1,
            self.shipping_address_line_2,
            self.shipping_city,
            self.shipping_state,
            self.shipping_postal_code,
            self.shipping_country
        ]
        return ', '.join(part for part in address_parts if part)
    
    @property
    def billing_full_address(self):
        address_parts = [
            self.billing_address_line_1,
            self.billing_address_line_2,
            self.billing_city,
            self.billing_state,
            self.billing_postal_code,
            self.billing_country
        ]
        return ', '.join(part for part in address_parts if part)


class OrderItem(models.Model):
    """Order item model"""
    
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey('products.Product', on_delete=models.CASCADE)
    
    # Product information at time of order
    product_name = models.CharField(_('product name'), max_length=255)
    product_sku = models.CharField(_('product SKU'), max_length=100)
    product_price = models.DecimalField(_('product price'), max_digits=10, decimal_places=2)
    
    quantity = models.PositiveIntegerField(_('quantity'), validators=[MinValueValidator(1)])
    total = models.DecimalField(_('total'), max_digits=10, decimal_places=2)
    
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    
    class Meta:
        verbose_name = _('Order Item')
        verbose_name_plural = _('Order Items')
        ordering = ['created_at']
    
    def __str__(self):
        return f"{self.quantity}x {self.product_name}"
    
    def save(self, *args, **kwargs):
        self.total = self.product_price * self.quantity
        super().save(*args, **kwargs)


class Cart(models.Model):
    """Shopping cart model"""
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='cart')
    
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    class Meta:
        verbose_name = _('Cart')
        verbose_name_plural = _('Carts')
    
    def __str__(self):
        return f"Cart for {self.user.full_name}"
    
    @property
    def total_items(self):
        return sum(item.quantity for item in self.items.all())
    
    @property
    def total_price(self):
        return sum(item.total for item in self.items.all())


class CartItem(models.Model):
    """Cart item model"""
    
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey('products.Product', on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(_('quantity'), validators=[MinValueValidator(1)])
    
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    class Meta:
        verbose_name = _('Cart Item')
        verbose_name_plural = _('Cart Items')
        unique_together = ['cart', 'product']
        ordering = ['created_at']
    
    def __str__(self):
        return f"{self.quantity}x {self.product.name}"
    
    @property
    def total(self):
        return self.product.current_price * self.quantity
