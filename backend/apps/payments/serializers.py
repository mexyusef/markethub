from rest_framework import serializers
from .models import Payment


class PaymentSerializer(serializers.ModelSerializer):
    """Payment serializer"""
    
    class Meta:
        model = Payment
        fields = [
            'id', 'payment_id', 'order', 'user', 'method', 'status',
            'amount', 'currency', 'external_payment_id', 'external_payment_status',
            'notes', 'failure_reason', 'created_at', 'updated_at', 'completed_at'
        ]
        read_only_fields = [
            'id', 'payment_id', 'user', 'external_payment_id', 'external_payment_status',
            'failure_reason', 'created_at', 'updated_at', 'completed_at'
        ]


class PaymentCreateSerializer(serializers.Serializer):
    """Serializer for creating payment intent"""
    
    order_id = serializers.IntegerField()
    payment_method = serializers.ChoiceField(choices=['stripe', 'paypal'])


class PaymentConfirmSerializer(serializers.Serializer):
    """Serializer for confirming payment"""
    
    payment_id = serializers.IntegerField()
    payment_intent_id = serializers.CharField(required=False)
    order_id = serializers.CharField(required=False)
    
    def validate(self, attrs):
        payment_method = self.context.get('payment_method')
        
        if payment_method == 'stripe' and not attrs.get('payment_intent_id'):
            raise serializers.ValidationError("Payment intent ID required for Stripe payments")
        
        if payment_method == 'paypal' and not attrs.get('order_id'):
            raise serializers.ValidationError("Order ID required for PayPal payments")
        
        return attrs
