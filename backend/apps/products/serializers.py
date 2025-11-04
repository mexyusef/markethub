from rest_framework import serializers
from .models import Product, Category, Brand, ProductImage, Review, Wishlist


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'


class BrandSerializer(serializers.ModelSerializer):
    class Meta:
        model = Brand
        fields = '__all__'


class ProductImageSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()
    all_sizes = serializers.SerializerMethodField()

    class Meta:
        model = ProductImage
        fields = [
            'id', 'image', 'alt_text', 'is_primary', 'sort_order',
            'is_processed', 'processed_images', 'processing_status',
            'image_url', 'all_sizes', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'is_processed', 'processed_images', 'processing_status',
            'created_at', 'updated_at'
        ]

    def get_image_url(self, obj):
        """Get the best available image URL"""
        if obj.is_processed and 'medium' in obj.processed_images:
            return obj.processed_images['medium']
        return obj.image.url if obj.image else None

    def get_all_sizes(self, obj):
        """Get all available image sizes"""
        return obj.get_all_sizes()


class ProductSerializer(serializers.ModelSerializer):
    images = ProductImageSerializer(many=True, read_only=True)
    category = CategorySerializer(read_only=True)
    brand = BrandSerializer(read_only=True)
    current_price = serializers.ReadOnlyField()
    is_on_sale = serializers.ReadOnlyField()
    discount_percentage = serializers.ReadOnlyField()
    
    class Meta:
        model = Product
        fields = '__all__'


class ReviewSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)
    
    class Meta:
        model = Review
        fields = '__all__'
        read_only_fields = ['user', 'is_approved', 'is_verified_purchase']
    
    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)


class WishlistSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    
    class Meta:
        model = Wishlist
        fields = '__all__'
