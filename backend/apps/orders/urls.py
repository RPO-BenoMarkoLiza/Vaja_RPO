from django.urls import path
from .views import OrderListCreateView, OrderDetailView, OrderCancelView, OrderPayView

app_name = 'orders'
urlpatterns = [
    path('', OrderListCreateView.as_view(), name='list'),
    path('<int:pk>/', OrderDetailView.as_view(), name='detail'),
    path('<int:pk>/cancel/', OrderCancelView.as_view(), name='cancel'),
    path('<int:pk>/pay/', OrderPayView.as_view(), name='pay'),
]
