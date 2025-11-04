from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    # Stripe payments
    path('stripe/create-intent/', views.create_payment_intent, name='stripe_create_intent'),
    path('stripe/confirm/', views.confirm_payment, name='stripe_confirm'),
    path('webhook/stripe/', views.stripe_webhook, name='stripe_webhook'),

    # PayPal payments
    path('paypal/create-order/', views.create_paypal_order, name='paypal_create_order'),
    path('paypal/capture/', views.capture_paypal_order, name='paypal_capture'),
    path('webhook/paypal/', views.paypal_webhook, name='paypal_webhook'),
]
