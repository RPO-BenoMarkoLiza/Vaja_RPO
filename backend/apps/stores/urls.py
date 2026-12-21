from django.urls import path

from .views import StoreDetailView, StoreListView

app_name = 'stores'
urlpatterns = [
    path('', StoreListView.as_view(), name='list'),
    path('<int:pk>/', StoreDetailView.as_view(), name='detail'),
]
