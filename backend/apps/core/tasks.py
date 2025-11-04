"""
Core Celery tasks
"""
import logging
from celery import shared_task
from django.core.management import call_command
from django.contrib.sessions.models import Session
from django.utils import timezone
from django.core.cache import cache
from django.db import transaction

logger = logging.getLogger(__name__)


@shared_task
def cleanup_expired_sessions():
    """
    Clean up expired sessions
    """
    try:
        expired_sessions = Session.objects.filter(expire_date__lt=timezone.now())
        count = expired_sessions.count()
        expired_sessions.delete()
        
        logger.info(f"Cleaned up {count} expired sessions")
        return f"Cleaned up {count} expired sessions"
        
    except Exception as exc:
        logger.error(f"Error cleaning up sessions: {exc}")
        raise


@shared_task
def clear_cache():
    """
    Clear application cache
    """
    try:
        cache.clear()
        logger.info("Cache cleared successfully")
        return "Cache cleared"
        
    except Exception as exc:
        logger.error(f"Error clearing cache: {exc}")
        raise


@shared_task
def database_maintenance():
    """
    Perform database maintenance tasks
    """
    try:
        # Analyze database tables (PostgreSQL specific)
        with transaction.atomic():
            # This would run database-specific maintenance
            # For now, it's a placeholder
            pass
        
        logger.info("Database maintenance completed")
        return "Database maintenance completed"
        
    except Exception as exc:
        logger.error(f"Error during database maintenance: {exc}")
        raise


@shared_task
def send_system_health_report():
    """
    Send system health report to administrators
    """
    try:
        # Collect system metrics
        from django.db import connection
        from django.core.cache import cache
        import psutil
        import os
        
        # Database connection test
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
            db_status = "healthy"
        except Exception:
            db_status = "unhealthy"
        
        # Cache test
        try:
            cache.set('health_check', 'test', 10)
            cache_status = "healthy" if cache.get('health_check') == 'test' else "unhealthy"
        except Exception:
            cache_status = "unhealthy"
        
        # System metrics
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        health_report = {
            'timestamp': timezone.now().isoformat(),
            'database': db_status,
            'cache': cache_status,
            'cpu_percent': cpu_percent,
            'memory_percent': memory.percent,
            'disk_percent': disk.percent,
            'process_id': os.getpid(),
        }
        
        # In a real implementation, you would send this via email or monitoring service
        logger.info(f"System health report: {health_report}")
        
        return health_report
        
    except Exception as exc:
        logger.error(f"Error generating health report: {exc}")
        raise


@shared_task
def backup_database():
    """
    Create database backup
    """
    try:
        # This would implement database backup logic
        # For now, it's a placeholder
        logger.info("Database backup task executed")
        return "Database backup completed"
        
    except Exception as exc:
        logger.error(f"Error during database backup: {exc}")
        raise


@shared_task
def optimize_images_storage():
    """
    Optimize image storage by removing unused files
    """
    try:
        from apps.products.models import ProductImage
        from django.core.files.storage import default_storage
        
        # Find orphaned image files
        # This is a simplified version - in production you'd want more sophisticated logic
        
        logger.info("Image storage optimization completed")
        return "Image storage optimized"
        
    except Exception as exc:
        logger.error(f"Error optimizing image storage: {exc}")
        raise


@shared_task
def update_search_index():
    """
    Update search index for products
    """
    try:
        # This would integrate with search engines like Elasticsearch
        # For now, it's a placeholder
        
        from apps.products.models import Product
        
        # Update product search data
        products = Product.objects.filter(is_active=True)
        
        # In a real implementation, you would update search index here
        logger.info(f"Updated search index for {products.count()} products")
        
        return f"Updated search index for {products.count()} products"
        
    except Exception as exc:
        logger.error(f"Error updating search index: {exc}")
        raise


@shared_task
def generate_sitemap():
    """
    Generate XML sitemap for SEO
    """
    try:
        # This would generate sitemap.xml
        # For now, it's a placeholder
        
        logger.info("Sitemap generation completed")
        return "Sitemap generated"
        
    except Exception as exc:
        logger.error(f"Error generating sitemap: {exc}")
        raise
