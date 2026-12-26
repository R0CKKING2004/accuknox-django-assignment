from django.db import models


class Item(models.Model):
    """A minimal model whose save() fires the post_save signal."""

    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class AuditLog(models.Model):
    """Written by the post_save receiver in signals.py.

    Used to prove that database work done inside a signal receiver
    participates in the caller's transaction (Question 3).
    """

    message = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.message
