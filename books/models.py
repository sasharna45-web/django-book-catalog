from django.db import models


class Book(models.Model):
    title = models.CharField()
    is_read = models.BooleanField(default=False)
