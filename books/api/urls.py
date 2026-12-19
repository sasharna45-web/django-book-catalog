from django.urls import path

from .views import ApiGetStats, ApiGetDetail

urlpatterns = [
    path("api/books/stats/", ApiGetStats.as_view(), name="api_stats"),
    path(
        "api/books/<int:book_id>/", ApiGetDetail.as_view(), name="api_detail"
    ),
]
