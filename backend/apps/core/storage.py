"""
Custom storage backends for AWS S3 and CloudFront
"""
import os
from django.conf import settings
from storages.backends.s3boto3 import S3Boto3Storage
from storages.utils import setting


class StaticStorage(S3Boto3Storage):
    """
    Storage for static files on S3
    """
    bucket_name = setting('AWS_STORAGE_BUCKET_NAME')
    location = 'static'
    default_acl = 'public-read'
    file_overwrite = True
    custom_domain = setting('AWS_CLOUDFRONT_DOMAIN', None)


class MediaStorage(S3Boto3Storage):
    """
    Storage for media files on S3
    """
    bucket_name = setting('AWS_STORAGE_BUCKET_NAME')
    location = 'media'
    default_acl = 'public-read'
    file_overwrite = False
    custom_domain = setting('AWS_CLOUDFRONT_DOMAIN', None)
    
    def _normalize_name(self, name):
        """
        Normalize the name to ensure proper S3 key format
        """
        # Remove leading slashes and normalize path
        name = name.lstrip('/')
        return super()._normalize_name(name)
    
    def url(self, name):
        """
        Return the URL for accessing the file
        """
        url = super().url(name)
        
        # If using CloudFront, ensure HTTPS
        if self.custom_domain and url.startswith('http://'):
            url = url.replace('http://', 'https://', 1)
        
        return url


class PrivateMediaStorage(S3Boto3Storage):
    """
    Storage for private media files (e.g., user documents)
    """
    bucket_name = setting('AWS_STORAGE_BUCKET_NAME')
    location = 'private'
    default_acl = 'private'
    file_overwrite = False
    querystring_auth = True
    querystring_expire = 3600  # 1 hour
    
    def url(self, name):
        """
        Return a signed URL for private files
        """
        return super().url(name)


def get_upload_path(instance, filename):
    """
    Generate upload path for product images
    """
    # Get file extension
    ext = filename.split('.')[-1].lower()
    
    # Generate new filename
    import uuid
    new_filename = f"{uuid.uuid4().hex}.{ext}"
    
    # Return path
    return f"products/{instance.product.id}/original/{new_filename}"


def get_processed_upload_path(product_id, size, filename):
    """
    Generate upload path for processed images
    """
    # Get file extension
    ext = filename.split('.')[-1].lower()
    
    # Generate new filename
    import uuid
    new_filename = f"{uuid.uuid4().hex}_{size}.{ext}"
    
    # Return path
    return f"products/{product_id}/processed/{new_filename}"
