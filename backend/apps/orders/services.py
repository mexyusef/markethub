"""
Order processing services
"""
import logging
from decimal import Decimal
from typing import Dict, Any, Optional
from django.db import transaction
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from .models import Order, OrderItem, Cart, CartItem
from apps.products.models import Product

User = get_user_model()
logger = logging.getLogger(__name__)


class OrderError(Exception):
    """Custom order processing error"""
    pass


class OrderService:
    """
    Order processing service
    """
    
    def create_order_from_cart(self, user: User, shipping_address: Dict[str, Any], 
                              billing_address: Optional[Dict[str, Any]] = None,
                              notes: str = '') -> Order:
        """
        Create an order from user's cart
        """
        try:
            # Get user's cart
            cart = Cart.objects.get(user=user)
            cart_items = cart.items.select_related('product').all()
            
            if not cart_items:
                raise OrderError("Cart is empty")
            
            # Validate cart items
            self._validate_cart_items(cart_items)
            
            # Calculate totals
            subtotal = self._calculate_subtotal(cart_items)
            tax_amount = self._calculate_tax(subtotal)
            shipping_amount = self._calculate_shipping(cart_items, shipping_address)
            total = subtotal + tax_amount + shipping_amount
            
            # Use billing address same as shipping if not provided
            if not billing_address:
                billing_address = shipping_address
            
            # Create order
            order = Order.objects.create(
                user=user,
                subtotal=subtotal,
                tax_amount=tax_amount,
                shipping_amount=shipping_amount,
                total=total,
                notes=notes,
                
                # Shipping address
                shipping_first_name=shipping_address['first_name'],
                shipping_last_name=shipping_address['last_name'],
                shipping_company=shipping_address.get('company', ''),
                shipping_address_line_1=shipping_address['address_line_1'],
                shipping_address_line_2=shipping_address.get('address_line_2', ''),
                shipping_city=shipping_address['city'],
                shipping_state=shipping_address['state'],
                shipping_postal_code=shipping_address['postal_code'],
                shipping_country=shipping_address['country'],
                shipping_phone=shipping_address.get('phone', ''),
                
                # Billing address
                billing_first_name=billing_address['first_name'],
                billing_last_name=billing_address['last_name'],
                billing_company=billing_address.get('company', ''),
                billing_address_line_1=billing_address['address_line_1'],
                billing_address_line_2=billing_address.get('address_line_2', ''),
                billing_city=billing_address['city'],
                billing_state=billing_address['state'],
                billing_postal_code=billing_address['postal_code'],
                billing_country=billing_address['country'],
                billing_phone=billing_address.get('phone', ''),
            )
            
            # Create order items
            for cart_item in cart_items:
                OrderItem.objects.create(
                    order=order,
                    product=cart_item.product,
                    product_name=cart_item.product.name,
                    product_sku=cart_item.product.sku,
                    product_price=cart_item.product.current_price,
                    quantity=cart_item.quantity,
                )
            
            # Update product stock
            self._update_product_stock(cart_items)
            
            # Clear cart
            cart_items.delete()
            
            logger.info(f"Order {order.order_number} created for user {user.id}")
            return order
            
        except Cart.DoesNotExist:
            raise OrderError("Cart not found")
        except Exception as e:
            logger.error(f"Error creating order for user {user.id}: {e}")
            raise OrderError(f"Failed to create order: {str(e)}")
    
    def _validate_cart_items(self, cart_items):
        """
        Validate cart items before creating order
        """
        for item in cart_items:
            product = item.product
            
            # Check if product is active
            if not product.is_active:
                raise OrderError(f"Product '{product.name}' is no longer available")
            
            # Check stock availability
            if product.manage_stock and product.stock_quantity < item.quantity:
                raise OrderError(
                    f"Insufficient stock for '{product.name}'. "
                    f"Available: {product.stock_quantity}, Requested: {item.quantity}"
                )
    
    def _calculate_subtotal(self, cart_items) -> Decimal:
        """
        Calculate order subtotal
        """
        subtotal = Decimal('0.00')
        for item in cart_items:
            subtotal += item.product.current_price * item.quantity
        return subtotal
    
    def _calculate_tax(self, subtotal: Decimal) -> Decimal:
        """
        Calculate tax amount
        """
        # Simple tax calculation - 8.5%
        # In production, this would be more sophisticated based on location
        tax_rate = Decimal('0.085')
        return subtotal * tax_rate
    
    def _calculate_shipping(self, cart_items, shipping_address: Dict[str, Any]) -> Decimal:
        """
        Calculate shipping cost
        """
        # Simple shipping calculation
        # In production, this would integrate with shipping providers
        
        # Free shipping for orders over $100
        subtotal = self._calculate_subtotal(cart_items)
        if subtotal >= Decimal('100.00'):
            return Decimal('0.00')
        
        # Standard shipping rate
        return Decimal('9.99')
    
    def _update_product_stock(self, cart_items):
        """
        Update product stock quantities
        """
        for item in cart_items:
            product = item.product
            if product.manage_stock:
                product.stock_quantity -= item.quantity
                product.purchase_count += item.quantity
                
                # Update stock status
                if product.stock_quantity <= 0:
                    product.stock_status = 'out_of_stock'
                elif product.stock_quantity <= product.low_stock_threshold:
                    product.stock_status = 'on_backorder'
                
                product.save(update_fields=[
                    'stock_quantity', 'purchase_count', 'stock_status'
                ])
    
    def cancel_order(self, order: Order, reason: str = '') -> bool:
        """
        Cancel an order and restore stock
        """
        try:
            if order.status not in ['pending', 'processing']:
                raise OrderError(f"Cannot cancel order with status: {order.status}")
            
            # Restore product stock
            for item in order.items.all():
                product = item.product
                if product.manage_stock:
                    product.stock_quantity += item.quantity
                    product.purchase_count -= item.quantity
                    
                    # Update stock status
                    if product.stock_quantity > 0:
                        product.stock_status = 'in_stock'
                    
                    product.save(update_fields=[
                        'stock_quantity', 'purchase_count', 'stock_status'
                    ])
            
            # Update order status
            order.status = 'cancelled'
            if reason:
                order.notes = f"{order.notes}\nCancellation reason: {reason}".strip()
            order.save()
            
            logger.info(f"Order {order.order_number} cancelled")
            return True
            
        except Exception as e:
            logger.error(f"Error cancelling order {order.id}: {e}")
            raise OrderError(f"Failed to cancel order: {str(e)}")
    
    def update_order_status(self, order: Order, new_status: str, 
                           tracking_number: str = '') -> bool:
        """
        Update order status
        """
        try:
            valid_statuses = ['pending', 'processing', 'shipped', 'delivered', 'cancelled', 'refunded']
            
            if new_status not in valid_statuses:
                raise OrderError(f"Invalid status: {new_status}")
            
            order.status = new_status
            
            if tracking_number:
                order.tracking_number = tracking_number
            
            # Set timestamps
            if new_status == 'shipped' and not order.shipped_at:
                from django.utils import timezone
                order.shipped_at = timezone.now()
            elif new_status == 'delivered' and not order.delivered_at:
                from django.utils import timezone
                order.delivered_at = timezone.now()
            
            order.save()
            
            logger.info(f"Order {order.order_number} status updated to {new_status}")
            return True
            
        except Exception as e:
            logger.error(f"Error updating order {order.id} status: {e}")
            raise OrderError(f"Failed to update order status: {str(e)}")


class CartService:
    """
    Shopping cart service
    """
    
    def add_to_cart(self, user: User, product_id: int, quantity: int = 1) -> CartItem:
        """
        Add item to cart
        """
        try:
            product = Product.objects.get(id=product_id, is_active=True)
            
            # Validate stock
            if product.manage_stock and product.stock_quantity < quantity:
                raise OrderError(f"Insufficient stock. Available: {product.stock_quantity}")
            
            # Get or create cart
            cart, created = Cart.objects.get_or_create(user=user)
            
            # Get or create cart item
            cart_item, created = CartItem.objects.get_or_create(
                cart=cart,
                product=product,
                defaults={'quantity': quantity}
            )
            
            if not created:
                # Update quantity
                new_quantity = cart_item.quantity + quantity
                
                # Validate total quantity
                if product.manage_stock and product.stock_quantity < new_quantity:
                    raise OrderError(f"Cannot add {quantity} more. Available: {product.stock_quantity - cart_item.quantity}")
                
                cart_item.quantity = new_quantity
                cart_item.save()
            
            logger.info(f"Added {quantity} of product {product_id} to cart for user {user.id}")
            return cart_item
            
        except Product.DoesNotExist:
            raise OrderError("Product not found or not available")
        except Exception as e:
            logger.error(f"Error adding to cart for user {user.id}: {e}")
            raise OrderError(f"Failed to add to cart: {str(e)}")
    
    def update_cart_item(self, user: User, cart_item_id: int, quantity: int) -> CartItem:
        """
        Update cart item quantity
        """
        try:
            cart_item = CartItem.objects.get(
                id=cart_item_id,
                cart__user=user
            )
            
            if quantity <= 0:
                cart_item.delete()
                return None
            
            # Validate stock
            product = cart_item.product
            if product.manage_stock and product.stock_quantity < quantity:
                raise OrderError(f"Insufficient stock. Available: {product.stock_quantity}")
            
            cart_item.quantity = quantity
            cart_item.save()
            
            return cart_item
            
        except CartItem.DoesNotExist:
            raise OrderError("Cart item not found")
        except Exception as e:
            logger.error(f"Error updating cart item {cart_item_id}: {e}")
            raise OrderError(f"Failed to update cart item: {str(e)}")
    
    def clear_cart(self, user: User) -> bool:
        """
        Clear user's cart
        """
        try:
            cart = Cart.objects.get(user=user)
            cart.items.all().delete()
            
            logger.info(f"Cart cleared for user {user.id}")
            return True
            
        except Cart.DoesNotExist:
            return True  # Cart doesn't exist, so it's already "cleared"
        except Exception as e:
            logger.error(f"Error clearing cart for user {user.id}: {e}")
            raise OrderError(f"Failed to clear cart: {str(e)}")
