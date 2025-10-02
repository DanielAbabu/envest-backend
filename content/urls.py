from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.registration_form, name='registration_form'),  # Registration form
    path('content/', views.content_list, name='content_list'),  # Read all content

    # CRUD operations
    path('content/<int:id>/', views.content_detail, name='content_detail'),  # Read single content
    path('content/create/', views.content_create, name='content_create'),  # Create content
    path('content/<int:id>/update/', views.content_update, name='content_update'),  # Update content
    path('content/<int:id>/delete/', views.content_delete, name='content_delete'),  # Delete content
]

