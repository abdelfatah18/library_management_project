# library/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from django.core.exceptions import PermissionDenied
from .models import Transaction, Book
from .serializers import CheckoutSerializer, TransactionSerializer, BookSerializer
from django.db import transaction
from rest_framework import viewsets

class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.all()
    serializer_class = BookSerializer

class TransactionViewSet(viewsets.ModelViewSet):
    queryset = Transaction.objects.all()
    serializer_class = TransactionSerializer

    def create(self, request, *args, **kwargs):
        return Response({"detail": "Use /transactions/checkout/ instead"}, status=400)





class CheckoutView(APIView):
    def post(self, request):
        serializer = CheckoutSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        tx = serializer.save()
        return Response(TransactionSerializer(tx).data, status=status.HTTP_201_CREATED)



class ReturnView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        tx_id = request.data.get('transaction_id')
        try:
            with transaction.atomic():
                tx = Transaction.objects.select_for_update().get(
                    pk=tx_id, user=request.user, returned_at__isnull=True
                )
                tx.returned_at = timezone.now()
                tx.save()

                # رجع نسخة الكتاب
                book = tx.book
                if book.copies_available < book.total_copies:
                    book.copies_available += 1
                    book.save()

        except Transaction.DoesNotExist:
            return Response(
                {"detail": "No active transaction found for this book."},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(TransactionSerializer(tx).data, status=status.HTTP_200_OK)
