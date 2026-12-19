from django.test import TestCase
from django.urls import reverse

from .models import Book


class BookTests(TestCase):

    def test_emty_read_stats(self):
        response = self.client.get(reverse("book_stats"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(0, response.context["read_status"])
        self.assertEqual(0, response.context["not_read_status"])
        self.assertEqual(0, response.context["book_quantity"])

    def test_read_stats(self):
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
        response = self.client.get(reverse("book_stats"))
        check_book_after = list(
            Book.objects.values_list("id", "title", "is_read").order_by("id")
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(3, response.context["read_status"])
        self.assertEqual(5, response.context["not_read_status"])
        self.assertEqual(8, response.context["book_quantity"])
        self.assertEqual(check_book_before, check_book_after)

    def test_get_page(self):
        book = Book.objects.create(id=1)
        book_2 = Book.objects.create(id=2)
        response = self.client.get(
            reverse("book_detail", kwargs={"book_id": book.id})
        )
        response_2 = self.client.get(
            reverse("book_detail", kwargs={"book_id": book_2.id})
        )
        context = response.context["selected_book"]
        context_2 = response_2.context["selected_book"]
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response_2.status_code, 200)
        self.assertEqual(book_2.id, context_2.id)
        self.assertEqual(context.id, book.id)

    def test_get_404(self):
        response = self.client.get("/books/99/")
        self.assertEqual(response.status_code, 404)

    def test_zero_books(self):
        response = self.client.get(reverse("book_list"))
        context = response.context["books"]
        count = len(context)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(count, 0)

    def test_sorted_view(self):
        objects = [
            Book(title="Мастер и Маргарита"),
            Book(title="Анна Каренина"),
        ]
        sorted_example = ["Анна Каренина", "Мастер и Маргарита"]
        Book.objects.bulk_create(objects)
        response = self.client.get(reverse("book_list"))
        titles = [name.title for name in response.context["books"]]
        self.assertEqual(response.status_code, 200)
        self.assertEqual(titles, sorted_example)

    def test_book_add(self):
        response = self.client.post(
            reverse("book_add"), data={"title": "Hobbit"}
        )
        book = Book.objects.get(title="Hobbit")
        self.assertRedirects(
            response,
            reverse("book_list"),
            status_code=302,
            fetch_redirect_response=False,
        )
        self.assertEqual(book.title, "Hobbit")

    def test_book_add_with_empty(self):
        count_before = Book.objects.count()
        response = self.client.post(reverse("book_add"), data={"title": ""})
        count_after = Book.objects.count()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(count_before, count_after)
        self.assertIn("title", response.context["form"].errors)

    def test_book_confirm_delete(self):
        book = Book.objects.create(title="Overlord")
        response = self.client.get(
            reverse("book_delete", kwargs={"book_id": book.id})
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(book.id, Book.objects.get(title="Overlord").id)

    def test_search_for_q_and_read_flag(self):
        Book.objects.create(title="Dune")
        Book.objects.create(title="The Hobbit", is_read=True)
        Book.objects.create(title="Hobbit Tales")
        response = self.client.get(
            reverse("book_list"), data={"q": "hob", "read": "0"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            ["Hobbit Tales"],
            [book.title for book in response.context["books"]],
        )
        self.assertContains(response, "<option value=\"0\" selected>")


class BookTestsWithCreated(TestCase):

    def setUp(self):
        self.book_first = Book.objects.create(
            title="The Hobbit", is_read=True
        )
        self.book_sec = Book.objects.create(title="Dune", is_read=True)
        self.example = ["Dune", "The Hobbit"]
        self.ex_hobb = ["The Hobbit"]

    def test_update(self):
        count_before = Book.objects.count()
        response = self.client.post(
            reverse("book_edit", kwargs={"book_id": self.book_sec.id}),
            data={"title": "Dune Messiah"},
        )
        count_after = Book.objects.count()
        self.assertRedirects(
            response,
            reverse("book_detail", kwargs={"book_id": self.book_sec.id}),
            status_code=302,
        )
        self.assertEqual(
            Book.objects.get(id=self.book_sec.id).title, "Dune Messiah"
        )
        self.assertEqual(count_before, count_after)

    def test_search(self):
        response_all = self.client.get(reverse("book_list"))
        response_search = self.client.get(
            reverse("book_list"), data={"q": "HoBb"}
        )
        response_search_with_space = self.client.get(
            reverse("book_list"), data={"q": "  HoBb  "}
        )
        name_with_space = [
            name.title for name in response_search_with_space.context["books"]
        ]
        search_list = [
            name.title for name in response_search.context["books"]
        ]
        all_books = [name.title for name in response_all.context["books"]]
        self.assertEqual(response_search_with_space.status_code, 200)
        self.assertEqual(response_all.status_code, 200)
        self.assertEqual(response_search.status_code, 200)
        self.assertEqual(self.ex_hobb, search_list)
        self.assertEqual(all_books, self.example)
        self.assertEqual(self.ex_hobb, name_with_space)

    def test_search_with_only_spaces(self):
        response = self.client.get(reverse("book_list"), data={"q": "  "})
        all_books = [name.title for name in response.context["books"]]
        self.assertEqual(response.status_code, 200)
        self.assertEqual(all_books, self.example)

    def test_book_delete(self):
        response = self.client.post(
            reverse("book_delete", kwargs={"book_id": self.book_first.id})
        )
        self.assertRedirects(response, reverse("book_list"))
        self.assertEqual(self.book_sec.id, Book.objects.get(title="Dune").id)
        self.assertEqual(Book.objects.count(), 1)

    def test_false_book_delete(self):
        empty_id = max(self.book_first.id, self.book_sec.id) + 1
        response = self.client.post(
            reverse(
                "book_delete",
                kwargs={"book_id": empty_id},
            )
        )
        self.assertEqual(response.status_code, 404)
        self.assertEqual(self.book_sec.id, Book.objects.get(title="Dune").id)
        self.assertEqual(
            self.book_first.id, Book.objects.get(title="The Hobbit").id
        )
        self.assertEqual(Book.objects.count(), 2)

    def test_read_flag(self):
        response = self.client.post(
            reverse("book_edit", kwargs={"book_id": self.book_sec.id}),
            data={"title": "Dune"},
        )
        self.assertRedirects(
            response,
            reverse("book_detail", kwargs={"book_id": self.book_sec.id}),
        )
        self.assertEqual(False, Book.objects.get(id=self.book_sec.id).is_read)
        self.assertEqual(
            True, Book.objects.get(id=self.book_first.id).is_read
        )
        self.assertEqual(
            self.book_sec.title, Book.objects.get(id=self.book_sec.id).title
        )
        self.assertEqual(
            self.book_first.title,
            Book.objects.get(id=self.book_first.id).title,
        )
        self.assertEqual(2, Book.objects.count())

    def test_not_valid_flag(self):
        response = self.client.post(
            reverse("book_edit", kwargs={"book_id": self.book_sec.id}),
            data={"title": ""},
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("title", response.context["form"].errors)
        self.assertEqual(True, Book.objects.get(id=self.book_sec.id).is_read)
        self.assertEqual(
            True, Book.objects.get(id=self.book_first.id).is_read
        )
        self.assertEqual(
            self.book_sec.title, Book.objects.get(id=self.book_sec.id).title
        )
        self.assertEqual(
            self.book_first.title,
            Book.objects.get(id=self.book_first.id).title,
        )
        self.assertEqual(2, Book.objects.count())
