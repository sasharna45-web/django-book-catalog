from django.test import TestCase
from django.urls import reverse

from ..models import Book


class ApiBookTests(TestCase):

    def test_empty_bd(self):
        response = self.client.get(reverse('api_stats'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(), {"total": 0, "read": 0, "unread": 0}
        )
        self.assertEqual(response['Content-Type'], 'application/json')

    def tests_another_status(self):
        books_to_create = [
            Book(title='Мастер и Маргарита', is_read=True),
            Book(title='Преступление и наказание', is_read=True),
            Book(title='1984', is_read=True),
            Book(title='Дюна', is_read=False),
            Book(title='Гарри Поттер и философский камень', is_read=False),
            Book(title='Три товарища', is_read=False),
            Book(title='Пикник на обочине', is_read=False),
            Book(title='Автостопом по галактике', is_read=False),
        ]
        Book.objects.bulk_create(books_to_create)
        check_book_before = list(
            Book.objects.values_list('id', 'title', 'is_read').order_by('id')
        )
        response = self.client.get(reverse('api_stats'))
        check_book_after = list(
            Book.objects.values_list('id', 'title', 'is_read').order_by('id')
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/json')
        self.assertEqual(check_book_before, check_book_after)
        self.assertEqual(
            response.json(), {"total": 8, "read": 3, "unread": 5}
        )
