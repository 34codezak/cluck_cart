from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='staff_dashboard'),
    path('orders/<int:order_id>/', views.order_detail, name='staff_order_detail'),
]