from rest_framework import status, generics, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import login
from django.utils.translation import gettext_lazy as _

from .models import User, UserProfile, Address
from .serializers import (
    UserRegistrationSerializer,
    UserLoginSerializer,
    UserProfileSerializer,
    UserProfileUpdateSerializer,
    ExtendedUserProfileSerializer,
    AddressSerializer,
    ChangePasswordSerializer,
    UserSummarySerializer
)


class UserRegistrationView(generics.CreateAPIView):
    """User registration endpoint"""
    
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        # Create user profile
        UserProfile.objects.get_or_create(user=user)
        
        return Response(
            {'message': _('User registered successfully. Please log in.')},
            status=status.HTTP_201_CREATED
        )


class UserLoginView(APIView):
    """User login endpoint"""
    
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        serializer = UserLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = serializer.validated_data['user']
        login(request, user)
        
        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        access_token = refresh.access_token
        
        # Update user profile analytics
        profile, created = UserProfile.objects.get_or_create(user=user)
        profile.login_count += 1
        profile.last_login_ip = self.get_client_ip(request)
        profile.save()
        
        # Serialize user data
        user_serializer = UserProfileSerializer(user)
        
        return Response({
            'access': str(access_token),
            'refresh': str(refresh),
            'user': user_serializer.data,
            'message': _('Login successful.')
        })
    
    def get_client_ip(self, request):
        """Get client IP address"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class UserLogoutView(APIView):
    """User logout endpoint"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
            return Response({'message': _('Logout successful.')})
        except Exception:
            return Response(
                {'error': _('Invalid token.')},
                status=status.HTTP_400_BAD_REQUEST
            )


class UserProfileView(generics.RetrieveUpdateAPIView):
    """User profile view and update"""
    
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        return self.request.user
    
    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return UserProfileUpdateSerializer
        return UserProfileSerializer


class ExtendedUserProfileView(generics.RetrieveUpdateAPIView):
    """Extended user profile view and update"""
    
    serializer_class = ExtendedUserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        profile, created = UserProfile.objects.get_or_create(user=self.request.user)
        return profile


class ChangePasswordView(APIView):
    """Change user password"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        
        return Response({'message': _('Password changed successfully.')})


class AddressListCreateView(generics.ListCreateAPIView):
    """List and create user addresses"""
    
    serializer_class = AddressSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Address.objects.filter(user=self.request.user)


class AddressDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, and delete user addresses"""
    
    serializer_class = AddressSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Address.objects.filter(user=self.request.user)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def set_default_address(request, address_id):
    """Set an address as default"""
    try:
        address = Address.objects.get(id=address_id, user=request.user)
        
        # Remove default from other addresses of the same type
        Address.objects.filter(
            user=request.user,
            type=address.type
        ).update(is_default=False)
        
        # Set this address as default
        address.is_default = True
        address.save()
        
        return Response({'message': _('Default address updated successfully.')})
    
    except Address.DoesNotExist:
        return Response(
            {'error': _('Address not found.')},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def user_dashboard(request):
    """User dashboard data"""
    user = request.user
    
    # Get user statistics
    from apps.orders.models import Order
    from apps.products.models import Review
    
    total_orders = Order.objects.filter(user=user).count()
    total_reviews = Review.objects.filter(user=user).count()
    
    # Get recent orders
    recent_orders = Order.objects.filter(user=user).order_by('-created_at')[:5]
    
    # Get addresses
    addresses = Address.objects.filter(user=user)
    
    return Response({
        'user': UserProfileSerializer(user).data,
        'statistics': {
            'total_orders': total_orders,
            'total_reviews': total_reviews,
        },
        'recent_orders': [
            {
                'id': order.id,
                'order_number': order.order_number,
                'status': order.status,
                'total': str(order.total),
                'created_at': order.created_at
            } for order in recent_orders
        ],
        'addresses': AddressSerializer(addresses, many=True).data
    })


class UserListView(generics.ListAPIView):
    """Public user list (for admin or public profiles)"""
    
    queryset = User.objects.filter(is_active=True)
    serializer_class = UserSummarySerializer
    permission_classes = [permissions.AllowAny]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                first_name__icontains=search
            ) | queryset.filter(
                last_name__icontains=search
            )
        return queryset
