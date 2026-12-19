from django.views.generic import (
    DetailView,
    ListView,
    CreateView,
    UpdateView,
    DeleteView,
)
from django.urls import reverse, reverse_lazy

from .models import Book


class BookDetailView(DetailView):
    model = Book
    template_name = "books/detail.html"
    pk_url_kwarg = "book_id"
    context_object_name = "selected_book"


class BookListView(ListView):
    template_name = "books/list.html"
    queryset = Book.objects.order_by("title")
    context_object_name = "books"
    allow_empty = True

    def get_queryset(self):
        queryset = super().get_queryset()
        query = self.request.GET.get("q")
        value = self.request.GET.get("read")
        if query is not None:
            result = query.strip()
            if result:
                queryset = queryset.filter(title__icontains=result)
        if value is not None:
            read_status = value.strip()
            if read_status == "1":
                choice = True
                return queryset.filter(is_read=choice)
            if read_status == "0":
                choice = False
                return queryset.filter(is_read=choice)
        return queryset


class BookCreateView(CreateView):
    model = Book
    fields = ("title", "is_read")
    template_name = "books/form.html"
    success_url = reverse_lazy("book_list")


class BookUpdateView(UpdateView):
    model = Book
    fields = ("title", "is_read")
    pk_url_kwarg = "book_id"
    template_name = "books/form.html"

    def get_success_url(self):
        return reverse("book_detail", kwargs={"book_id": self.object.pk})


class BookDeleteView(DeleteView):
    model = Book
    template_name = "books/confirm_delete.html"
    success_url = reverse_lazy("book_list")
    pk_url_kwarg = "book_id"


class BookStatsListView(ListView):
    model = Book
    template_name = "books/book_stats.html"
    context_object_name = "book_stats"
    allow_empty = True

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["book_quantity"] = self.get_queryset().count()
        context["read_status"] = (
            self.get_queryset().filter(is_read=True).count()
        )
        context["not_read_status"] = (
            self.get_queryset().filter(is_read=False).count()
        )
        return context
