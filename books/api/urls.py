from django.urls import path

from .views import ApiGetStats

urlpatterns = [
    path('api/books/stats/', ApiGetStats.as_view(), name='api_stats')
]
