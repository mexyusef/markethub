from django.db import models
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
from django.utils.text import slugify
from django.core.validators import MinValueValidator, MaxValueValidator
from django.urls import reverse
import uuid

User = get_user_model()


class Category(models.Model):
    """Product category model"""
    
    name = models.CharField(_('name'), max_length=255)
    slug = models.SlugField(_('slug'), unique=True, blank=True)
    description = models.TextField(_('description'), blank=True)
    image = models.ImageField(_('image'), upload_to='categories/', blank=True, null=True)
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='children')
    
    # SEO fields
    meta_title = models.CharField(_('meta title'), max_length=255, blank=True)
    meta_description = models.TextField(_('meta description'), max_length=500, blank=True)
    
    # Display options
    is_active = models.BooleanField(_('is active'), default=True)
    sort_order = models.PositiveIntegerField(_('sort order'), default=0)
    
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    class Meta:
        verbose_name = _('Category')
        verbose_name_plural = _('Categories')
        ordering = ['sort_order', 'name']
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)
    
    @property
    def full_path(self):
        """Return full category path"""
        if self.parent:
            return f"{self.parent.full_path} > {self.name}"
        return self.name


class Brand(models.Model):
    """Product brand model"""
    
    name = models.CharField(_('name'), max_length=255)
    slug = models.SlugField(_('slug'), unique=True, blank=True)
    description = models.TextField(_('description'), blank=True)
    logo = models.ImageField(_('logo'), upload_to='brands/', blank=True, null=True)
    website = models.URLField(_('website'), blank=True)
    
    is_active = models.BooleanField(_('is active'), default=True)
    
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    class Meta:
        verbose_name = _('Brand')
        verbose_name_plural = _('Brands')
        ordering = ['name']
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Product(models.Model):
    """Product model"""
    
    PRODUCT_TYPES = [
        ('simple', _('Simple')),
        ('variable', _('Variable')),
        ('grouped', _('Grouped')),
        ('external', _('External')),
    ]
    
    STOCK_STATUS = [
        ('in_stock', _('In Stock')),
        ('out_of_stock', _('Out of Stock')),
        ('on_backorder', _('On Backorder')),
    ]
    
    # Basic information
    name = models.CharField(_('name'), max_length=255)
    slug = models.SlugField(_('slug'), unique=True, blank=True)
    description = models.TextField(_('description'), blank=True)
    short_description = models.TextField(_('short description'), max_length=500, blank=True)
    
    # Product type and categorization
    product_type = models.CharField(_('product type'), max_length=20, choices=PRODUCT_TYPES, default='simple')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='products')
    brand = models.ForeignKey(Brand, on_delete=models.SET_NULL, null=True, blank=True, related_name='products')
    
    # Pricing
    price = models.DecimalField(_('price'), max_digits=10, decimal_places=2)
    sale_price = models.DecimalField(_('sale price'), max_digits=10, decimal_places=2, null=True, blank=True)
    cost_price = models.DecimalField(_('cost price'), max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Inventory
    sku = models.CharField(_('SKU'), max_length=100, unique=True, blank=True)
    stock_quantity = models.PositiveIntegerField(_('stock quantity'), default=0)
    stock_status = models.CharField(_('stock status'), max_length=20, choices=STOCK_STATUS, default='in_stock')
    manage_stock = models.BooleanField(_('manage stock'), default=True)
    low_stock_threshold = models.PositiveIntegerField(_('low stock threshold'), default=5)
    
    # Physical attributes
    weight = models.DecimalField(_('weight'), max_digits=8, decimal_places=2, null=True, blank=True)
    length = models.DecimalField(_('length'), max_digits=8, decimal_places=2, null=True, blank=True)
    width = models.DecimalField(_('width'), max_digits=8, decimal_places=2, null=True, blank=True)
    height = models.DecimalField(_('height'), max_digits=8, decimal_places=2, null=True, blank=True)
    
    # SEO fields
    meta_title = models.CharField(_('meta title'), max_length=255, blank=True)
    meta_description = models.TextField(_('meta description'), max_length=500, blank=True)
    
    # Status and visibility
    is_active = models.BooleanField(_('is active'), default=True)
    is_featured = models.BooleanField(_('is featured'), default=False)
    is_digital = models.BooleanField(_('is digital'), default=False)
    
    # Analytics
    view_count = models.PositiveIntegerField(_('view count'), default=0)
    purchase_count = models.PositiveIntegerField(_('purchase count'), default=0)
    
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    class Meta:
        verbose_name = _('Product')
        verbose_name_plural = _('Products')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['sku']),
            models.Index(fields=['is_active', 'is_featured']),
            models.Index(fields=['category', 'is_active']),
        ]
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        if not self.sku:
            self.sku = f"PRD-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)
    
    @property
    def current_price(self):
        """Return current price (sale price if available, otherwise regular price)"""
        return self.sale_price if self.sale_price else self.price
    
    @property
    def is_on_sale(self):
        """Check if product is on sale"""
        return self.sale_price is not None and self.sale_price < self.price
    
    @property
    def discount_percentage(self):
        """Calculate discount percentage"""
        if self.is_on_sale:
            return round(((self.price - self.sale_price) / self.price) * 100, 2)
        return 0
    
    @property
    def is_in_stock(self):
        """Check if product is in stock"""
        if not self.manage_stock:
            return True
        return self.stock_quantity > 0
    
    @property
    def is_low_stock(self):
        """Check if product is low in stock"""
        if not self.manage_stock:
            return False
        return self.stock_quantity <= self.low_stock_threshold
    
    def get_absolute_url(self):
        return reverse('products:detail', kwargs={'slug': self.slug})


class ProductImage(models.Model):
    """Product image model"""

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(_('image'), upload_to='products/')
    alt_text = models.CharField(_('alt text'), max_length=255, blank=True)
    is_primary = models.BooleanField(_('is primary'), default=False)
    sort_order = models.PositiveIntegerField(_('sort order'), default=0)

    # Image processing fields
    is_processed = models.BooleanField(_('is processed'), default=False)
    processed_images = models.JSONField(_('processed images'), default=dict, blank=True)
    processing_status = models.CharField(
        _('processing status'),
        max_length=20,
        choices=[
            ('pending', _('Pending')),
            ('processing', _('Processing')),
            ('completed', _('Completed')),
            ('failed', _('Failed')),
        ],
        default='pending'
    )

    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)

    class Meta:
        verbose_name = _('Product Image')
        verbose_name_plural = _('Product Images')
        ordering = ['sort_order', 'created_at']

    def __str__(self):
        return f"Image for {self.product.name}"

    def save(self, *args, **kwargs):
        # Ensure only one primary image per product
        if self.is_primary:
            ProductImage.objects.filter(product=self.product, is_primary=True).update(is_primary=False)
        super().save(*args, **kwargs)

    def get_image_url(self, size='medium'):
        """Get processed image URL for specific size"""
        if self.is_processed and size in self.processed_images:
            return self.processed_images[size]
        return self.image.url if self.image else None

    def get_all_sizes(self):
        """Get all available image sizes"""
        if self.is_processed:
            return self.processed_images
        return {'original': self.image.url if self.image else None}


class ProductAttribute(models.Model):
    """Product attribute model (e.g., Color, Size)"""
    
    name = models.CharField(_('name'), max_length=100)
    slug = models.SlugField(_('slug'), unique=True, blank=True)
    
    class Meta:
        verbose_name = _('Product Attribute')
        verbose_name_plural = _('Product Attributes')
        ordering = ['name']
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class ProductAttributeValue(models.Model):
    """Product attribute value model"""
    
    attribute = models.ForeignKey(ProductAttribute, on_delete=models.CASCADE, related_name='values')
    value = models.CharField(_('value'), max_length=100)
    slug = models.SlugField(_('slug'), blank=True)
    
    class Meta:
        verbose_name = _('Product Attribute Value')
        verbose_name_plural = _('Product Attribute Values')
        unique_together = ['attribute', 'value']
        ordering = ['attribute', 'value']
    
    def __str__(self):
        return f"{self.attribute.name}: {self.value}"
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.value)
        super().save(*args, **kwargs)


class Review(models.Model):
    """Product review model"""
    
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    rating = models.PositiveIntegerField(_('rating'), validators=[MinValueValidator(1), MaxValueValidator(5)])
    title = models.CharField(_('title'), max_length=255)
    comment = models.TextField(_('comment'))
    
    # Moderation
    is_approved = models.BooleanField(_('is approved'), default=False)
    is_verified_purchase = models.BooleanField(_('is verified purchase'), default=False)
    
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    class Meta:
        verbose_name = _('Review')
        verbose_name_plural = _('Reviews')
        unique_together = ['product', 'user']
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Review by {self.user.full_name} for {self.product.name}"


class Wishlist(models.Model):
    """User wishlist model"""
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='wishlist_items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='wishlist_items')
    
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    
    class Meta:
        verbose_name = _('Wishlist Item')
        verbose_name_plural = _('Wishlist Items')
        unique_together = ['user', 'product']
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.full_name}'s wishlist: {self.product.name}"
