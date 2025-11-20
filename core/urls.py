from django.urls import path
from . import views

urlpatterns = [
    # Main CRUD endpoints
    path('login/', views.LoginAPIView.as_view(), name='school-login'),
    path('schools/', views.SchoolAdminAPIView.as_view(), name='school-list-create'),
    path('schools/<int:pk>/', views.SchoolAdminAPIView.as_view(), name='school-detail'),
    
    # Restore endpoint for soft-deleted schools
    path('schools/<int:pk>/restore/', views.SchoolRestoreAPIView.as_view(), name='school-restore'),
]