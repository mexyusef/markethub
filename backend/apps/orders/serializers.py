from rest_framework import serializers
from .models import Order, OrderItem, Cart, CartItem
from apps.products.serializers import ProductSerializer


class OrderItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    total = serializers.ReadOnlyField()

    class Meta:
        model = OrderItem
        fields = [
            'id', 'product', 'product_name', 'product_sku', 'product_price',
            'quantity', 'total', 'created_at'
        ]


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    shipping_full_name = serializers.ReadOnlyField()
    billing_full_name = serializers.ReadOnlyField()
    shipping_full_address = serializers.ReadOnlyField()
    billing_full_address = serializers.ReadOnlyField()

    class Meta:
        model = Order
        fields = [
            'id', 'order_number', 'user', 'status', 'tracking_number',
            'subtotal', 'tax_amount', 'shipping_amount', 'discount_amount', 'total',
            'shipping_first_name', 'shipping_last_name', 'shipping_company',
            'shipping_address_line_1', 'shipping_address_line_2', 'shipping_city',
            'shipping_state', 'shipping_postal_code', 'shipping_country', 'shipping_phone',
            'shipping_full_name', 'shipping_full_address',
            'billing_first_name', 'billing_last_name', 'billing_company',
            'billing_address_line_1', 'billing_address_line_2', 'billing_city',
            'billing_state', 'billing_postal_code', 'billing_country', 'billing_phone',
            'billing_full_name', 'billing_full_address',
            'notes', 'items', 'created_at', 'updated_at', 'shipped_at', 'delivered_at'
        ]
        read_only_fields = [
            'id', 'order_number', 'user', 'subtotal', 'tax_amount', 'shipping_amount',
            'discount_amount', 'total', 'created_at', 'updated_at', 'shipped_at', 'delivered_at'
        ]


class AddressSerializer(serializers.Serializer):
    """Address serializer for order creation"""
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150)
    company = serializers.CharField(max_length=255, required=False, allow_blank=True)
    address_line_1 = serializers.CharField(max_length=255)
    address_line_2 = serializers.CharField(max_length=255, required=False, allow_blank=True)
    city = serializers.CharField(max_length=100)
    state = serializers.CharField(max_length=100)
    postal_code = serializers.CharField(max_length=20)
    country = serializers.CharField(max_length=100)
    phone = serializers.CharField(max_length=20, required=False, allow_blank=True)


class OrderCreateSerializer(serializers.Serializer):
    """Serializer for creating orders"""
    shipping_address = AddressSerializer()
    billing_address = AddressSerializer(required=False)
    notes = serializers.CharField(max_length=1000, required=False, allow_blank=True)


class CartItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    total = serializers.ReadOnlyField()

    class Meta:
        model = CartItem
        fields = [
            'id', 'product', 'quantity', 'total', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    total_items = serializers.ReadOnlyField()
    total_price = serializers.ReadOnlyField()

    class Meta:
        model = Cart
        fields = [
            'id', 'user', 'items', 'total_items', 'total_price',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']


class AddToCartSerializer(serializers.Serializer):
    """Serializer for adding items to cart"""
    product_id = serializers.IntegerField()
    quantity = serializers.IntegerField(min_value=1, default=1)


class UpdateCartItemSerializer(serializers.Serializer):
    """Serializer for updating cart items"""
    quantity = serializers.IntegerField(min_value=0)
