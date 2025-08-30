from django.urls import path
from .views import (
    PhotoListView, PhotoDetailView, PhotoCreateView, PhotoUpdateView, PhotoDeleteView,
    AlbumDetailView, AlbumCreateView, AlbumUpdateView, AlbumDeleteView,
    favorites_view, api_favorite_add, api_favorite_remove, generate_share_token
)

app_name = 'gallery'

urlpatterns = [
    # Photos CRUD
    path('photos/<int:pk>/', PhotoDetailView.as_view(), name='photo_detail'),
    path('photos/create/', PhotoCreateView.as_view(), name='photo_create'),
    path('photos/<int:pk>/edit/', PhotoUpdateView.as_view(), name='photo_edit'),
    path('photos/<int:pk>/delete/', PhotoDeleteView.as_view(), name='photo_delete'),
    path('photos/<int:pk>/share/', generate_share_token, name='photo_share'),  # token gen (AJAX or normal)

    # Albums CRUD
    path('albums/<int:pk>/', AlbumDetailView.as_view(), name='album_detail'),
    path('albums/create/', AlbumCreateView.as_view(), name='album_create'),
    path('albums/<int:pk>/edit/', AlbumUpdateView.as_view(), name='album_edit'),
    path('albums/<int:pk>/delete/', AlbumDeleteView.as_view(), name='album_delete'),

    # Favorites page & API
    path('favorites/', favorites_view, name='favorites'),
    path('api/favorites/add/', api_favorite_add, name='api_favorite_add'),
    path('api/favorites/remove/', api_favorite_remove, name='api_favorite_remove'),
]
