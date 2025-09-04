from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import BookViewSet, TransactionViewSet, CheckoutView, ReturnView

router = DefaultRouter()
router.register(r'books', BookViewSet, basename='book')
router.register(r'transactions', TransactionViewSet, basename='transaction')

urlpatterns = [
    
    path('transactions/checkout/', CheckoutView.as_view(), name='checkout'),
    path('transactions/return/', ReturnView.as_view(), name='return'),
    path('', include(router.urls)),
]

