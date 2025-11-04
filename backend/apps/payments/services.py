"""
Payment processing services
"""
import logging
import stripe
from decimal import Decimal
from typing import Dict, Any, Optional, Tuple
from django.conf import settings
from django.utils.translation import gettext_lazy as _
from .models import Payment

logger = logging.getLogger(__name__)

# Configure Stripe
stripe.api_key = getattr(settings, 'STRIPE_SECRET_KEY', '')


class PaymentError(Exception):
    """Custom payment processing error"""
    pass


class StripePaymentService:
    """
    Stripe payment processing service
    """
    
    def __init__(self):
        self.api_key = getattr(settings, 'STRIPE_SECRET_KEY', '')
        if not self.api_key:
            logger.warning("Stripe API key not configured")
    
    def create_payment_intent(self, amount: Decimal, currency: str = 'usd', 
                            metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Create a Stripe payment intent
        """
        try:
            # Convert amount to cents
            amount_cents = int(amount * 100)
            
            intent = stripe.PaymentIntent.create(
                amount=amount_cents,
                currency=currency.lower(),
                metadata=metadata or {},
                automatic_payment_methods={
                    'enabled': True,
                },
            )
            
            return {
                'client_secret': intent.client_secret,
                'payment_intent_id': intent.id,
                'amount': amount,
                'currency': currency,
                'status': intent.status,
            }
            
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error creating payment intent: {e}")
            raise PaymentError(f"Payment processing error: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error creating payment intent: {e}")
            raise PaymentError("Payment processing failed")
    
    def confirm_payment_intent(self, payment_intent_id: str) -> Dict[str, Any]:
        """
        Confirm a payment intent
        """
        try:
            intent = stripe.PaymentIntent.retrieve(payment_intent_id)
            
            return {
                'payment_intent_id': intent.id,
                'status': intent.status,
                'amount': Decimal(intent.amount) / 100,
                'currency': intent.currency,
                'charges': intent.charges.data if intent.charges else [],
            }
            
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error confirming payment: {e}")
            raise PaymentError(f"Payment confirmation error: {str(e)}")
    
    def create_refund(self, payment_intent_id: str, amount: Optional[Decimal] = None) -> Dict[str, Any]:
        """
        Create a refund for a payment
        """
        try:
            refund_data = {'payment_intent': payment_intent_id}
            
            if amount:
                refund_data['amount'] = int(amount * 100)
            
            refund = stripe.Refund.create(**refund_data)
            
            return {
                'refund_id': refund.id,
                'amount': Decimal(refund.amount) / 100,
                'currency': refund.currency,
                'status': refund.status,
            }
            
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error creating refund: {e}")
            raise PaymentError(f"Refund processing error: {str(e)}")
    
    def handle_webhook(self, payload: bytes, signature: str) -> Dict[str, Any]:
        """
        Handle Stripe webhook
        """
        try:
            webhook_secret = getattr(settings, 'STRIPE_WEBHOOK_SECRET', '')
            event = stripe.Webhook.construct_event(payload, signature, webhook_secret)
            
            return {
                'event_type': event['type'],
                'event_id': event['id'],
                'data': event['data'],
            }
            
        except ValueError as e:
            logger.error(f"Invalid webhook payload: {e}")
            raise PaymentError("Invalid webhook payload")
        except stripe.error.SignatureVerificationError as e:
            logger.error(f"Invalid webhook signature: {e}")
            raise PaymentError("Invalid webhook signature")


class PayPalPaymentService:
    """
    PayPal payment processing service
    """
    
    def __init__(self):
        self.client_id = getattr(settings, 'PAYPAL_CLIENT_ID', '')
        self.client_secret = getattr(settings, 'PAYPAL_CLIENT_SECRET', '')
        self.mode = getattr(settings, 'PAYPAL_MODE', 'sandbox')
        
        if not self.client_id or not self.client_secret:
            logger.warning("PayPal credentials not configured")
    
    def create_order(self, amount: Decimal, currency: str = 'USD') -> Dict[str, Any]:
        """
        Create a PayPal order
        """
        try:
            # This is a simplified implementation
            # In production, you would use the PayPal SDK
            
            order_data = {
                'order_id': f"PAYPAL_{int(amount * 100)}_{currency}",
                'amount': amount,
                'currency': currency,
                'status': 'created',
            }
            
            return order_data
            
        except Exception as e:
            logger.error(f"PayPal error creating order: {e}")
            raise PaymentError(f"PayPal order creation failed: {str(e)}")
    
    def capture_order(self, order_id: str) -> Dict[str, Any]:
        """
        Capture a PayPal order
        """
        try:
            # This is a simplified implementation
            # In production, you would use the PayPal SDK
            
            return {
                'order_id': order_id,
                'status': 'completed',
                'capture_id': f"CAPTURE_{order_id}",
            }
            
        except Exception as e:
            logger.error(f"PayPal error capturing order: {e}")
            raise PaymentError(f"PayPal order capture failed: {str(e)}")


class PaymentProcessor:
    """
    Main payment processor that handles different payment methods
    """
    
    def __init__(self):
        self.stripe_service = StripePaymentService()
        self.paypal_service = PayPalPaymentService()
    
    def create_payment(self, order, payment_method: str, **kwargs) -> Payment:
        """
        Create a payment record
        """
        payment = Payment.objects.create(
            order=order,
            user=order.user,
            method=payment_method,
            amount=order.total,
            currency='USD',  # This could be configurable
            status='pending',
        )
        
        return payment
    
    def process_payment(self, payment: Payment, **kwargs) -> Tuple[bool, str]:
        """
        Process a payment using the appropriate service
        """
        try:
            if payment.method == 'stripe':
                return self._process_stripe_payment(payment, **kwargs)
            elif payment.method == 'paypal':
                return self._process_paypal_payment(payment, **kwargs)
            else:
                return False, f"Unsupported payment method: {payment.method}"
                
        except PaymentError as e:
            payment.status = 'failed'
            payment.failure_reason = str(e)
            payment.save()
            return False, str(e)
        except Exception as e:
            logger.error(f"Unexpected error processing payment {payment.id}: {e}")
            payment.status = 'failed'
            payment.failure_reason = "Payment processing failed"
            payment.save()
            return False, "Payment processing failed"
    
    def _process_stripe_payment(self, payment: Payment, **kwargs) -> Tuple[bool, str]:
        """
        Process Stripe payment
        """
        payment_intent_id = kwargs.get('payment_intent_id')
        if not payment_intent_id:
            return False, "Payment intent ID required for Stripe payments"
        
        # Confirm the payment intent
        result = self.stripe_service.confirm_payment_intent(payment_intent_id)
        
        payment.external_payment_id = payment_intent_id
        payment.external_payment_status = result['status']
        
        if result['status'] == 'succeeded':
            payment.status = 'completed'
            payment.save()
            return True, "Payment completed successfully"
        else:
            payment.status = 'failed'
            payment.failure_reason = f"Payment status: {result['status']}"
            payment.save()
            return False, f"Payment failed with status: {result['status']}"
    
    def _process_paypal_payment(self, payment: Payment, **kwargs) -> Tuple[bool, str]:
        """
        Process PayPal payment
        """
        order_id = kwargs.get('order_id')
        if not order_id:
            return False, "Order ID required for PayPal payments"
        
        # Capture the PayPal order
        result = self.paypal_service.capture_order(order_id)
        
        payment.external_payment_id = order_id
        payment.external_payment_status = result['status']
        
        if result['status'] == 'completed':
            payment.status = 'completed'
            payment.save()
            return True, "Payment completed successfully"
        else:
            payment.status = 'failed'
            payment.failure_reason = f"PayPal status: {result['status']}"
            payment.save()
            return False, f"Payment failed with status: {result['status']}"
    
    def refund_payment(self, payment: Payment, amount: Optional[Decimal] = None) -> Tuple[bool, str]:
        """
        Refund a payment
        """
        try:
            if payment.method == 'stripe' and payment.external_payment_id:
                result = self.stripe_service.create_refund(
                    payment.external_payment_id, 
                    amount
                )
                
                # Create refund record
                refund_payment = Payment.objects.create(
                    order=payment.order,
                    user=payment.user,
                    method=payment.method,
                    amount=-(amount or payment.amount),
                    currency=payment.currency,
                    status='completed',
                    external_payment_id=result['refund_id'],
                    notes=f"Refund for payment {payment.id}",
                )
                
                return True, "Refund processed successfully"
            else:
                return False, "Refund not supported for this payment method"
                
        except PaymentError as e:
            return False, str(e)
        except Exception as e:
            logger.error(f"Error processing refund for payment {payment.id}: {e}")
            return False, "Refund processing failed"


# Global payment processor instance
payment_processor = PaymentProcessor()
