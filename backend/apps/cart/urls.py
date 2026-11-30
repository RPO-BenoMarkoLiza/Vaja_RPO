from django.urls import path
from .views import CartView, CartAddView, CartItemView

app_name = 'cart'
urlpatterns = [
    path('', CartView.as_view(), name='detail'),
    path('items/', CartAddView.as_view(), name='add'),
    path('items/<int:pk>/', CartItemView.as_view(), name='item'),
]
