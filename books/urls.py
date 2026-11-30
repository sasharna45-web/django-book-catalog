from django.urls import path, include

from .views import (
    BookDetailView,
    BookCreateView,
    BookListView,
    BookUpdateView,
    BookDeleteView,
    BookStatsListView,
)

urlpatterns = [
    path(
        'books/<int:book_id>/', BookDetailView.as_view(), name='book_detail'
    ),
    path('books/', BookListView.as_view(), name='book_list'),
    path('books/add/', BookCreateView.as_view(), name='book_add'),
    path(
        'books/<int:book_id>/edit/',
        BookUpdateView.as_view(),
        name='book_edit',
    ),
    path(
        'books/<int:book_id>/delete/',
        BookDeleteView.as_view(),
        name='book_delete',
    ),
    path('books/stats/', BookStatsListView.as_view(), name='book_stats'),
    path('', include('books.api.urls')),
]
