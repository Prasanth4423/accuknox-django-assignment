from django.db import models


class Author(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Book(models.Model):
    title = models.CharField(max_length=200)
    author = models.ForeignKey(Author, on_delete=models.CASCADE)

    def __str__(self):
        return self.title


class SignalLog(models.Model):
    """A row created inside a signal receiver (used in Question 3)."""

    message = models.CharField(max_length=200)

    def __str__(self):
        return self.message
