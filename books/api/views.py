import json

from django.http import Http404, JsonResponse
from django.views.generic import DetailView, ListView

from ..models import Book


def bad_request(message: str):
    return JsonResponse(
        {"error": message},
        status=400,
        json_dumps_params={"ensure_ascii": False},
    )


def book_not_found(message):
    return JsonResponse(
        {"detail": message},
        status=404,
        json_dumps_params={"ensure_ascii": False},
    )


class ApiGetStats(ListView):
    model = Book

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

    def render_to_response(self, context, **response_kwargs):
        data = {
            "total": context["book_quantity"],
            "read": context["read_status"],
            "unread": context["not_read_status"],
        }
        return JsonResponse(data, json_dumps_params={"ensure_ascii": False})


class ApiGetDetail(DetailView):
    model = Book
    pk_url_kwarg = "book_id"

    def get(self, request, *args, **kwargs):
        try:
            return super().get(request, *args, **kwargs)
        except Http404:
            return book_not_found("Книга не найдена")

    def patch(self, request, *args, **kwargs):
        try:
            self.object = self.get_object()
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return bad_request("Некорректный Json")
        except Http404:
            return book_not_found("Книга не найдена")

        if not isinstance(data, dict):
            return bad_request("Тело запроса должно быть JSON-объектом")
        if "is_read" in data:
            value = data["is_read"]
            if isinstance(value, bool):
                self.object.is_read = data.get("is_read")
                self.object.save(update_fields=["is_read"])
            else:
                return bad_request("is_read должен быть булевым значением")
        return JsonResponse(
            {
                "id": self.object.id,
                "title": self.object.title,
                "is_read": self.object.is_read,
            }
        )

    def render_to_response(self, context, **response_kwargs):
        book = context["object"]
        return JsonResponse(
            {"id": book.id, "title": book.title, "is_read": book.is_read},
            json_dumps_params={"ensure_ascii": False},
        )
