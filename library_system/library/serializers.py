# library/serializers.py
from rest_framework import serializers
from .models import Book, Transaction

class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = '__all__'


class TransactionSerializer(serializers.ModelSerializer):
    book = BookSerializer(read_only=True)   # هيعرض تفاصيل الكتاب مش بس الـ ID
    user = serializers.StringRelatedField(read_only=True)  # هيعرض اسم المستخدم

    class Meta:
        model = Transaction
        fields = '__all__'


class CheckoutSerializer(serializers.Serializer):
    book_id = serializers.IntegerField()

    def validate_book_id(self, value):
        try:
            book = Book.objects.get(pk=value)
        except Book.DoesNotExist:
            raise serializers.ValidationError("Book not found")

        if book.copies_available < 1:
            raise serializers.ValidationError("No copies available")

        self.context['book'] = book
        return value

    def create(self, validated_data):
        user = self.context['request'].user
        book = self.context['book']

        # تأكد إن المستخدم ماخدش نفس الكتاب ولسه مرجعوش
        if Transaction.objects.filter(user=user, book=book, returned_at__isnull=True).exists():
            raise serializers.ValidationError("You already checked out this book")

        # إنشاء transaction جديدة
        tx = Transaction.objects.create(user=user, book=book)

        # تقليل عدد النسخ
        book.copies_available -= 1
        book.save()

        return tx

