from rest_framework import generics, permissions, filters, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from django_filters.rest_framework import DjangoFilterBackend
from django.shortcuts import get_object_or_404
from .models import Product, Category, Review, Wishlist, ProductImage
from .serializers import ProductSerializer, CategorySerializer, ReviewSerializer, WishlistSerializer, ProductImageSerializer
from .tasks import process_product_image
from apps.core.image_utils import image_processor


class ProductListView(generics.ListAPIView):
    """List products with filtering and search"""
    queryset = Product.objects.filter(is_active=True)
    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'brand', 'is_featured']
    search_fields = ['name', 'description', 'short_description']
    ordering_fields = ['name', 'price', 'created_at']
    ordering = ['-created_at']


class ProductDetailView(generics.RetrieveAPIView):
    """Product detail view"""
    queryset = Product.objects.filter(is_active=True)
    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]


class ProductBySlugView(generics.RetrieveAPIView):
    """Get product by slug"""
    queryset = Product.objects.filter(is_active=True)
    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = 'slug'


class ProductSearchView(generics.ListAPIView):
    """Product search view"""
    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]
    
    def get_queryset(self):
        query = self.request.query_params.get('q', '')
        if query:
            return Product.objects.filter(
                name__icontains=query,
                is_active=True
            )
        return Product.objects.none()


class CategoryListView(generics.ListAPIView):
    """List categories"""
    queryset = Category.objects.filter(is_active=True)
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]


class CategoryDetailView(generics.RetrieveAPIView):
    """Category detail view"""
    queryset = Category.objects.filter(is_active=True)
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]


class ReviewListCreateView(generics.ListCreateAPIView):
    """List and create product reviews"""
    serializer_class = ReviewSerializer
    
    def get_queryset(self):
        product_id = self.kwargs['product_id']
        return Review.objects.filter(product_id=product_id, is_approved=True)
    
    def get_permissions(self):
        if self.request.method == 'POST':
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]


class ReviewDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Review detail view"""
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Review.objects.filter(user=self.request.user)


class WishlistView(generics.ListAPIView):
    """User wishlist view"""
    serializer_class = WishlistSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Wishlist.objects.filter(user=self.request.user)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def add_to_wishlist(request):
    """Add product to wishlist"""
    # Implementation will be added later
    return Response({'message': 'Added to wishlist'})


@api_view(['DELETE'])
@permission_classes([permissions.IsAuthenticated])
def remove_from_wishlist(request, product_id):
    """Remove product from wishlist"""
    # Implementation will be added later
    return Response({'message': 'Removed from wishlist'})


class ProductImageUploadView(generics.CreateAPIView):
    """Upload product images with automatic processing"""

    serializer_class = ProductImageSerializer
    permission_classes = [permissions.IsAuthenticated]  # Adjust based on your needs
    parser_classes = [MultiPartParser, FormParser]

    def create(self, request, *args, **kwargs):
        product_id = kwargs.get('product_id')
        product = get_object_or_404(Product, id=product_id)

        # Validate image file
        image_file = request.FILES.get('image')
        if not image_file:
            return Response(
                {'error': 'No image file provided'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Validate image using our processor
        try:
            image_data = image_file.read()
            image_info = image_processor.get_image_info(image_data)

            # Reset file pointer
            image_file.seek(0)

        except Exception as e:
            return Response(
                {'error': f'Invalid image file: {str(e)}'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Create ProductImage instance
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Save with product
        product_image = serializer.save(product=product)

        # Return response with image info
        response_data = serializer.data
        response_data.update({
            'image_info': image_info,
            'processing_status': product_image.processing_status,
            'message': 'Image uploaded successfully. Processing will begin shortly.'
        })

        return Response(response_data, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def product_image_status(request, image_id):
    """Get processing status of a product image"""
    try:
        image = ProductImage.objects.get(id=image_id)
        return Response({
            'id': image.id,
            'processing_status': image.processing_status,
            'is_processed': image.is_processed,
            'processed_images': image.processed_images,
            'created_at': image.created_at,
            'updated_at': image.updated_at,
        })
    except ProductImage.DoesNotExist:
        return Response(
            {'error': 'Image not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def reprocess_image(request, image_id):
    """Reprocess a product image"""
    try:
        image = ProductImage.objects.get(id=image_id)

        if not image.image:
            return Response(
                {'error': 'No image file to process'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Reset processing status
        image.processing_status = 'processing'
        image.is_processed = False
        image.processed_images = {}
        image.save()

        # Queue processing task
        process_product_image.delay(image.id, image.image.name)

        return Response({
            'message': 'Image reprocessing queued successfully',
            'processing_status': image.processing_status
        })

    except ProductImage.DoesNotExist:
        return Response(
            {'error': 'Image not found'},
            status=status.HTTP_404_NOT_FOUND
        )
