from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.conf import settings
from .models import ProductImage, Product


@receiver(post_save, sender=ProductImage)
def process_product_image(sender, instance, created, **kwargs):
    """Process product image after upload"""
    if created:
        # Set as primary if no primary image exists
        if not instance.product.images.filter(is_primary=True).exists():
            instance.is_primary = True
            instance.save(update_fields=['is_primary'])

        # Queue image processing task
        if instance.image and not instance.is_processed:
            from .tasks import process_product_image
            instance.processing_status = 'processing'
            instance.save(update_fields=['processing_status'])

            # Delay the task to allow file to be fully uploaded
            process_product_image.apply_async(
                args=[instance.id, instance.image.name],
                countdown=5  # Wait 5 seconds
            )


@receiver(post_delete, sender=ProductImage)
def reassign_primary_image(sender, instance, **kwargs):
    """Reassign primary image if deleted"""
    if instance.is_primary:
        first_image = instance.product.images.first()
        if first_image:
            first_image.is_primary = True
            first_image.save(update_fields=['is_primary'])


@receiver(post_save, sender=Product)
def update_product_search_index(sender, instance, created, **kwargs):
    """Update search index when product is saved"""
    # This would integrate with search engines like Elasticsearch
    # For now, it's a placeholder
    pass
