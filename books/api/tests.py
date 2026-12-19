from django.test import TestCase
from django.urls import reverse

from ..models import Book


class ApiBookTests(TestCase):

    def test_path_status(self):
        book = Book.objects.create(title="Мастер и Маргарита", is_read=True)
        response = self.client.patch(
            reverse("api_detail", kwargs={"book_id": book.id}),
            data={"is_read": False},
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(False, Book.objects.get(id=book.id).is_read)

    def test_empty_bd(self):
        response = self.client.get(reverse("api_stats"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(), {"total": 0, "read": 0, "unread": 0}
        )
        self.assertEqual(response["Content-Type"], "application/json")

    def tests_another_status(self):
        books_to_create = [
            Book(title="Мастер и Маргарита", is_read=True),
            Book(title="Преступление и наказание", is_read=True),
            Book(title="1984", is_read=True),
            Book(title="Дюна", is_read=False),
            Book(title="Гарри Поттер и философский камень", is_read=False),
            Book(title="Три товарища", is_read=False),
            Book(title="Пикник на обочине", is_read=False),
            Book(title="Автостопом по галактике", is_read=False),
        ]
        Book.objects.bulk_create(books_to_create)
        check_book_before = list(
            Book.objects.values_list("id", "title", "is_read").order_by("id")
        )
        response = self.client.get(reverse("api_stats"))
        check_book_after = list(
            Book.objects.values_list("id", "title", "is_read").order_by("id")
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/json")
        self.assertEqual(check_book_before, check_book_after)
        self.assertEqual(
            response.json(), {"total": 8, "read": 3, "unread": 5}
        )

    def test_changes_status(self):
        Book.objects.create(title="Мастер и Маргарита", is_read=True)
        book_second = Book.objects.create(
            title="Преступление и наказание", is_read=False
        )
        api_response_before = self.client.get(reverse("api_stats"))
        response = self.client.post(
            reverse("book_edit", kwargs={"book_id": book_second.id}),
            data={"title": "Преступление и наказание", "is_read": True},
        )
        api_response_after = self.client.get(reverse("api_stats"))
        self.assertRedirects(
            response,
            reverse("book_detail", kwargs={"book_id": book_second.id}),
            status_code=302,
        )
        self.assertEqual(api_response_before.status_code, 200)
        self.assertEqual(api_response_after.status_code, 200)
        self.assertEqual(Book.objects.get(id=book_second.id).is_read, True)
        self.assertEqual(
            api_response_before.json(), {"total": 2, "read": 1, "unread": 1}
        )
        self.assertEqual(
            api_response_after.json(), {"total": 2, "read": 2, "unread": 0}
        )

    def test_detail_book(self):
        Book.objects.create(title="Мастер и Маргарита", is_read=True)
        book_second = Book.objects.create(
            title="Преступление и наказание", is_read=False
        )
        response = self.client.get(
            reverse("api_detail", kwargs={"book_id": book_second.id})
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                "id": book_second.id,
                "title": book_second.title,
                "is_read": book_second.is_read,
            },
        )

    def test_404(self):
        response = self.client.get(
            reverse("api_detail", kwargs={"book_id": 1})
        )
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json(), {"detail": "Книга не найдена"})

    def test_404_read_status(self):
        response = self.client.patch(
            reverse("api_detail", kwargs={"book_id": 1}),
            data={"is_read": False},
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json(), {"detail": "Книга не найдена"})

    def test_uncorect_json(self):
        book = Book.objects.create(
            title="Преступление и наказание", is_read=True
        )
        response = self.client.patch(
            reverse("api_detail", kwargs={"book_id": book.id}),
            data={"is_read": "false"},
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json(),
            {"error": "is_read должен быть булевым значением"},
        )
        self.assertEqual(Book.objects.get(id=book.id).is_read, True)

    def test_null_json(self):
        book = Book.objects.create(
            title="Преступление и наказание", is_read=True
        )
        response = self.client.patch(
            reverse("api_detail", kwargs={"book_id": book.id}),
            data="null",
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json(),
            {"error": "Тело запроса должно быть JSON-объектом"},
        )
        self.assertEqual(Book.objects.get(id=book.id).is_read, True)
