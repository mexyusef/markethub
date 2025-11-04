from django.urls import path
from . import views

app_name = 'products'

urlpatterns = [
    # Products
    path('', views.ProductListView.as_view(), name='product_list'),
    path('<int:pk>/', views.ProductDetailView.as_view(), name='product_detail'),
    path('slug/<slug:slug>/', views.ProductBySlugView.as_view(), name='product_by_slug'),
    path('search/', views.ProductSearchView.as_view(), name='product_search'),
    
    # Categories
    path('categories/', views.CategoryListView.as_view(), name='category_list'),
    path('categories/<int:pk>/', views.CategoryDetailView.as_view(), name='category_detail'),
    
    # Reviews
    path('<int:product_id>/reviews/', views.ReviewListCreateView.as_view(), name='review_list'),
    path('reviews/<int:pk>/', views.ReviewDetailView.as_view(), name='review_detail'),
    
    # Wishlist
    path('wishlist/', views.WishlistView.as_view(), name='wishlist'),
    path('wishlist/add/', views.add_to_wishlist, name='add_to_wishlist'),
    path('wishlist/remove/<int:product_id>/', views.remove_from_wishlist, name='remove_from_wishlist'),

    # Image management
    path('<int:product_id>/images/upload/', views.ProductImageUploadView.as_view(), name='image_upload'),
    path('images/<int:image_id>/status/', views.product_image_status, name='image_status'),
    path('images/<int:image_id>/reprocess/', views.reprocess_image, name='reprocess_image'),
]
