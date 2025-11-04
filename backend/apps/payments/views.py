import json
import logging
from decimal import Decimal
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.http import HttpResponse
from apps.orders.models import Order
from .models import Payment
from .services import payment_processor, PaymentError
from .serializers import PaymentSerializer

logger = logging.getLogger(__name__)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_payment_intent(request):
    """Create payment intent for Stripe"""
    try:
        order_id = request.data.get('order_id')
        if not order_id:
            return Response(
                {'error': 'Order ID is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        order = get_object_or_404(Order, id=order_id, user=request.user)

        # Create payment record
        payment = payment_processor.create_payment(order, 'stripe')

        # Create Stripe payment intent
        intent_data = payment_processor.stripe_service.create_payment_intent(
            amount=order.total,
            currency='usd',
            metadata={
                'order_id': str(order.id),
                'payment_id': str(payment.id),
                'user_id': str(request.user.id),
            }
        )

        # Update payment with external ID
        payment.external_payment_id = intent_data['payment_intent_id']
        payment.save()

        return Response({
            'client_secret': intent_data['client_secret'],
            'payment_id': payment.id,
            'amount': str(order.total),
        })

    except PaymentError as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )
    except Exception as e:
        logger.error(f"Error creating payment intent: {e}")
        return Response(
            {'error': 'Payment processing failed'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def confirm_payment(request):
    """Confirm payment completion"""
    try:
        payment_id = request.data.get('payment_id')
        payment_intent_id = request.data.get('payment_intent_id')

        if not payment_id or not payment_intent_id:
            return Response(
                {'error': 'Payment ID and payment intent ID are required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        payment = get_object_or_404(Payment, id=payment_id, user=request.user)

        # Process the payment
        success, message = payment_processor.process_payment(
            payment,
            payment_intent_id=payment_intent_id
        )

        if success:
            # Update order status
            order = payment.order
            order.status = 'processing'
            order.save()

            return Response({
                'message': message,
                'payment': PaymentSerializer(payment).data,
                'order_status': order.status,
            })
        else:
            return Response(
                {'error': message},
                status=status.HTTP_400_BAD_REQUEST
            )

    except Exception as e:
        logger.error(f"Error confirming payment: {e}")
        return Response(
            {'error': 'Payment confirmation failed'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_paypal_order(request):
    """Create PayPal order"""
    try:
        order_id = request.data.get('order_id')
        if not order_id:
            return Response(
                {'error': 'Order ID is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        order = get_object_or_404(Order, id=order_id, user=request.user)

        # Create payment record
        payment = payment_processor.create_payment(order, 'paypal')

        # Create PayPal order
        paypal_order = payment_processor.paypal_service.create_order(
            amount=order.total,
            currency='USD'
        )

        # Update payment with external ID
        payment.external_payment_id = paypal_order['order_id']
        payment.save()

        return Response({
            'order_id': paypal_order['order_id'],
            'payment_id': payment.id,
            'amount': str(order.total),
        })

    except PaymentError as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )
    except Exception as e:
        logger.error(f"Error creating PayPal order: {e}")
        return Response(
            {'error': 'PayPal order creation failed'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def capture_paypal_order(request):
    """Capture PayPal order"""
    try:
        payment_id = request.data.get('payment_id')
        order_id = request.data.get('order_id')

        if not payment_id or not order_id:
            return Response(
                {'error': 'Payment ID and order ID are required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        payment = get_object_or_404(Payment, id=payment_id, user=request.user)

        # Process the payment
        success, message = payment_processor.process_payment(
            payment,
            order_id=order_id
        )

        if success:
            # Update order status
            order = payment.order
            order.status = 'processing'
            order.save()

            return Response({
                'message': message,
                'payment': PaymentSerializer(payment).data,
                'order_status': order.status,
            })
        else:
            return Response(
                {'error': message},
                status=status.HTTP_400_BAD_REQUEST
            )

    except Exception as e:
        logger.error(f"Error capturing PayPal order: {e}")
        return Response(
            {'error': 'PayPal order capture failed'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def stripe_webhook(request):
    """Stripe webhook handler"""
    try:
        payload = request.body
        signature = request.META.get('HTTP_STRIPE_SIGNATURE', '')

        event_data = payment_processor.stripe_service.handle_webhook(payload, signature)

        # Handle different event types
        event_type = event_data['event_type']

        if event_type == 'payment_intent.succeeded':
            # Handle successful payment
            payment_intent = event_data['data']['object']
            payment_intent_id = payment_intent['id']

            try:
                payment = Payment.objects.get(external_payment_id=payment_intent_id)
                if payment.status != 'completed':
                    payment.status = 'completed'
                    payment.save()

                    # Update order status
                    order = payment.order
                    order.status = 'processing'
                    order.save()

            except Payment.DoesNotExist:
                logger.warning(f"Payment not found for intent {payment_intent_id}")

        elif event_type == 'payment_intent.payment_failed':
            # Handle failed payment
            payment_intent = event_data['data']['object']
            payment_intent_id = payment_intent['id']

            try:
                payment = Payment.objects.get(external_payment_id=payment_intent_id)
                payment.status = 'failed'
                payment.failure_reason = 'Payment failed via webhook'
                payment.save()

            except Payment.DoesNotExist:
                logger.warning(f"Payment not found for intent {payment_intent_id}")

        return HttpResponse(status=200)

    except PaymentError as e:
        logger.error(f"Stripe webhook error: {e}")
        return HttpResponse(status=400)
    except Exception as e:
        logger.error(f"Unexpected webhook error: {e}")
        return HttpResponse(status=500)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def paypal_webhook(request):
    """PayPal webhook handler"""
    try:
        # PayPal webhook implementation would go here
        # For now, it's a placeholder

        logger.info("PayPal webhook received")
        return HttpResponse(status=200)

    except Exception as e:
        logger.error(f"PayPal webhook error: {e}")
        return HttpResponse(status=500)
