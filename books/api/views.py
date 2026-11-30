from django.http import JsonResponse
from django.views.generic import ListView

from ..models import Book


class ApiGetStats(ListView):
    model = Book

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['book_quantity'] = self.get_queryset().count()
        context['read_status'] = (
            self.get_queryset().filter(is_read=True).count()
        )
        context['not_read_status'] = (
            self.get_queryset().filter(is_read=False).count()
        )
        return context

    def render_to_response(self, context, **response_kwargs):
        data = {
            "total": context['book_quantity'],
            "read": context['read_status'],
            "unread": context['not_read_status'],
        }
        return JsonResponse(data, json_dumps_params={'ensure_ascii': False})
