from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.db import connection
from django.core.cache import cache
import time


@api_view(['GET'])
@permission_classes([AllowAny])
def health_check(request):
    """Health check endpoint"""
    
    # Check database connection
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        db_status = "healthy"
    except Exception as e:
        db_status = f"unhealthy: {str(e)}"
    
    # Check cache connection
    try:
        cache.set('health_check', 'test', 10)
        cache_value = cache.get('health_check')
        cache_status = "healthy" if cache_value == 'test' else "unhealthy"
    except Exception as e:
        cache_status = f"unhealthy: {str(e)}"
    
    return Response({
        'status': 'healthy',
        'timestamp': time.time(),
        'services': {
            'database': db_status,
            'cache': cache_status,
        }
    })


@api_view(['GET'])
@permission_classes([AllowAny])
def site_stats(request):
    """Basic site statistics"""
    
    from apps.accounts.models import User
    from apps.products.models import Product, Category
    from apps.orders.models import Order
    
    try:
        stats = {
            'users': User.objects.count(),
            'products': Product.objects.filter(is_active=True).count(),
            'categories': Category.objects.filter(is_active=True).count(),
            'orders': Order.objects.count(),
        }
    except Exception:
        stats = {
            'users': 0,
            'products': 0,
            'categories': 0,
            'orders': 0,
        }
    
    return Response(stats)
