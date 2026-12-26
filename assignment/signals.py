"""Signal receivers for the assignment.

The receiver below is connected when the app loads (see apps.py).
It writes an AuditLog row every time an Item is created. That row is
the evidence used in Question 3: if the caller's transaction rolls
back, this row rolls back with it.
"""

import threading

from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import AuditLog, Item

# Records what the receiver observed, so the demo command and tests
# can inspect it without extra database queries.
receiver_observations = []


@receiver(post_save, sender=Item, dispatch_uid="assignment_item_created_log")
def log_item_created(sender, instance, created, **kwargs):
    if not created:
        return
    receiver_observations.append(
        {
            "item_name": instance.name,
            "thread_id": threading.get_ident(),
            "thread_name": threading.current_thread().name,
        }
    )
    AuditLog.objects.create(message=f"Item created: {instance.name}")
