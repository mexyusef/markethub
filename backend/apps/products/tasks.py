"""
Celery tasks for product image processing
"""
import os
import logging
from io import BytesIO
from typing import Tuple, List
from celery import shared_task
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.conf import settings
from PIL import Image, ImageOps
from PIL.ExifTags import ORIENTATION
import pillow_heif
from .models import Product, ProductImage

# Register HEIF opener with Pillow
pillow_heif.register_heif_opener()

logger = logging.getLogger(__name__)

# Image processing settings
THUMBNAIL_SIZES = {
    'small': (150, 150),
    'medium': (300, 300),
    'large': (600, 600),
    'xlarge': (1200, 1200),
}

SUPPORTED_FORMATS = ['JPEG', 'PNG', 'WEBP', 'HEIF', 'HEIC']
OUTPUT_FORMAT = 'WEBP'
QUALITY = 85


@shared_task(bind=True, max_retries=3)
def process_product_image(self, product_image_id: int, original_image_path: str):
    """
    Process a product image: optimize, create thumbnails, and upload to S3
    """
    try:
        product_image = ProductImage.objects.get(id=product_image_id)
        logger.info(f"Processing image {product_image_id} for product {product_image.product.name}")
        
        # Download original image
        with default_storage.open(original_image_path, 'rb') as image_file:
            image_data = image_file.read()
        
        # Process the image
        processed_images = optimize_and_resize_image(image_data, original_image_path)
        
        # Upload processed images
        uploaded_urls = {}
        for size_name, image_content in processed_images.items():
            # Generate filename
            base_name = os.path.splitext(os.path.basename(original_image_path))[0]
            filename = f"products/{product_image.product.id}/{base_name}_{size_name}.webp"
            
            # Upload to storage
            saved_path = default_storage.save(filename, ContentFile(image_content))
            uploaded_urls[size_name] = default_storage.url(saved_path)
            
            logger.info(f"Uploaded {size_name} image: {saved_path}")
        
        # Update product image with processed URLs
        product_image.processed_images = uploaded_urls
        product_image.is_processed = True
        product_image.save()
        
        # Clean up original if it's not the main image
        if not product_image.is_primary:
            try:
                default_storage.delete(original_image_path)
            except Exception as e:
                logger.warning(f"Could not delete original image {original_image_path}: {e}")
        
        logger.info(f"Successfully processed image {product_image_id}")
        return uploaded_urls
        
    except ProductImage.DoesNotExist:
        logger.error(f"ProductImage {product_image_id} not found")
        raise
    except Exception as exc:
        logger.error(f"Error processing image {product_image_id}: {exc}")
        if self.request.retries < self.max_retries:
            logger.info(f"Retrying image processing for {product_image_id}")
            raise self.retry(countdown=60 * (self.request.retries + 1))
        raise


@shared_task
def bulk_process_product_images(product_id: int):
    """
    Process all images for a product
    """
    try:
        product = Product.objects.get(id=product_id)
        images = product.images.filter(is_processed=False)
        
        logger.info(f"Processing {images.count()} images for product {product.name}")
        
        for image in images:
            process_product_image.delay(image.id, image.image.name)
        
        return f"Queued {images.count()} images for processing"
        
    except Product.DoesNotExist:
        logger.error(f"Product {product_id} not found")
        raise


@shared_task
def cleanup_old_images():
    """
    Clean up old processed images that are no longer needed
    """
    # This task would implement cleanup logic for old images
    # For now, it's a placeholder
    logger.info("Image cleanup task executed")
    return "Cleanup completed"


@shared_task
def update_product_analytics():
    """
    Update product analytics and search indexes
    """
    from django.db.models import Count, Avg
    
    try:
        # Update product review counts and ratings
        products = Product.objects.annotate(
            review_count=Count('reviews', filter=models.Q(reviews__is_approved=True)),
            avg_rating=Avg('reviews__rating', filter=models.Q(reviews__is_approved=True))
        )
        
        for product in products:
            product.review_count = product.review_count or 0
            product.average_rating = product.avg_rating or 0
            product.save(update_fields=['review_count', 'average_rating'])
        
        logger.info(f"Updated analytics for {products.count()} products")
        return f"Updated {products.count()} products"
        
    except Exception as exc:
        logger.error(f"Error updating product analytics: {exc}")
        raise


def optimize_and_resize_image(image_data: bytes, original_filename: str) -> dict:
    """
    Optimize and resize image to multiple sizes
    """
    try:
        # Open image
        image = Image.open(BytesIO(image_data))
        
        # Handle EXIF orientation
        image = fix_image_orientation(image)
        
        # Convert to RGB if necessary
        if image.mode in ('RGBA', 'LA', 'P'):
            # Create white background for transparency
            background = Image.new('RGB', image.size, (255, 255, 255))
            if image.mode == 'P':
                image = image.convert('RGBA')
            background.paste(image, mask=image.split()[-1] if image.mode == 'RGBA' else None)
            image = background
        elif image.mode != 'RGB':
            image = image.convert('RGB')
        
        processed_images = {}
        
        # Create different sizes
        for size_name, (width, height) in THUMBNAIL_SIZES.items():
            # Resize image maintaining aspect ratio
            resized_image = resize_image_with_aspect_ratio(image, width, height)
            
            # Save to bytes
            output = BytesIO()
            resized_image.save(
                output,
                format=OUTPUT_FORMAT,
                quality=QUALITY,
                optimize=True
            )
            
            processed_images[size_name] = output.getvalue()
        
        return processed_images
        
    except Exception as exc:
        logger.error(f"Error processing image {original_filename}: {exc}")
        raise


def fix_image_orientation(image: Image.Image) -> Image.Image:
    """
    Fix image orientation based on EXIF data
    """
    try:
        exif = image._getexif()
        if exif is not None:
            orientation = exif.get(ORIENTATION)
            if orientation == 3:
                image = image.rotate(180, expand=True)
            elif orientation == 6:
                image = image.rotate(270, expand=True)
            elif orientation == 8:
                image = image.rotate(90, expand=True)
    except (AttributeError, KeyError, TypeError):
        # No EXIF data or orientation info
        pass
    
    return image


def resize_image_with_aspect_ratio(image: Image.Image, max_width: int, max_height: int) -> Image.Image:
    """
    Resize image maintaining aspect ratio
    """
    # Calculate aspect ratio
    aspect_ratio = image.width / image.height
    
    # Calculate new dimensions
    if aspect_ratio > max_width / max_height:
        # Width is the limiting factor
        new_width = max_width
        new_height = int(max_width / aspect_ratio)
    else:
        # Height is the limiting factor
        new_height = max_height
        new_width = int(max_height * aspect_ratio)
    
    # Resize image
    resized_image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
    
    return resized_image


def validate_image_file(image_file) -> Tuple[bool, str]:
    """
    Validate uploaded image file
    """
    try:
        # Check file size (max 10MB)
        if image_file.size > 10 * 1024 * 1024:
            return False, "Image file too large. Maximum size is 10MB."
        
        # Check file format
        image = Image.open(image_file)
        if image.format not in SUPPORTED_FORMATS:
            return False, f"Unsupported image format. Supported formats: {', '.join(SUPPORTED_FORMATS)}"
        
        # Check image dimensions (max 5000x5000)
        if image.width > 5000 or image.height > 5000:
            return False, "Image dimensions too large. Maximum size is 5000x5000 pixels."
        
        # Check for minimum dimensions (at least 100x100)
        if image.width < 100 or image.height < 100:
            return False, "Image too small. Minimum size is 100x100 pixels."
        
        return True, "Valid image file"
        
    except Exception as exc:
        return False, f"Invalid image file: {str(exc)}"
