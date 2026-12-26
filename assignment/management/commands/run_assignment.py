"""Print a live demonstration of every assignment answer.

Run after `python manage.py migrate`:

    python manage.py run_assignment
"""

import threading
import time

from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models.signals import post_save

from assignment.models import AuditLog, Item
from assignment.rectangle import Rectangle
from assignment.signals import receiver_observations


class Command(BaseCommand):
    help = "Demonstrate the Django Signals and Rectangle answers."

    def handle(self, *args, **options):
        self.q1_synchronous()
        self.q2_same_thread()
        self.q3_same_transaction()
        self.rectangle()

    def q1_synchronous(self):
        self.stdout.write("\nQ1. Synchronous or asynchronous by default?")
        events = []

        def slow_receiver(sender, instance, created, **kwargs):
            if not created:
                return
            events.append("receiver started")
            time.sleep(0.2)
            events.append("receiver finished")

        post_save.connect(
            slow_receiver, sender=Item, dispatch_uid="demo_q1_slow_receiver"
        )
        try:
            events.append("before save")
            start = time.perf_counter()
            Item.objects.create(name="demo-q1")
            elapsed = time.perf_counter() - start
            events.append("after save")
        finally:
            post_save.disconnect(sender=Item, dispatch_uid="demo_q1_slow_receiver")

        for event in events:
            self.stdout.write(f"   {event}")
        self.stdout.write(f"   save() took {elapsed:.2f}s (receiver slept 0.20s)")
        self.stdout.write(
            "   => SYNCHRONOUS: save() returned only after the receiver finished."
        )

    def q2_same_thread(self):
        self.stdout.write("\nQ2. Same thread as the caller?")
        receiver_observations.clear()
        caller_id = threading.get_ident()
        Item.objects.create(name="demo-q2")
        receiver_id = receiver_observations[-1]["thread_id"]
        self.stdout.write(f"   caller thread id:   {caller_id}")
        self.stdout.write(f"   receiver thread id: {receiver_id}")
        self.stdout.write("   => YES: identical thread id, no new thread was created.")

    def q3_same_transaction(self):
        self.stdout.write("\nQ3. Same database transaction as the caller?")
        with transaction.atomic():
            Item.objects.create(name="demo-q3")
            inside_items = Item.objects.filter(name="demo-q3").count()
            inside_logs = AuditLog.objects.filter(
                message="Item created: demo-q3"
            ).count()
            transaction.set_rollback(True)
        after_items = Item.objects.filter(name="demo-q3").count()
        after_logs = AuditLog.objects.filter(message="Item created: demo-q3").count()
        self.stdout.write(
            f"   inside transaction:  Item rows={inside_items}, "
            f"receiver AuditLog rows={inside_logs}"
        )
        self.stdout.write(
            f"   after rollback:      Item rows={after_items}, "
            f"receiver AuditLog rows={after_logs}"
        )
        self.stdout.write(
            "   => YES: the receiver's row rolled back with the caller's row."
        )

    def rectangle(self):
        self.stdout.write("\nTopic 2. Rectangle class")
        rectangle = Rectangle(3, 5)
        self.stdout.write(f"   Rectangle(3, 5) iterated: {list(rectangle)}")
        for entry in rectangle:
            self.stdout.write(f"   yielded: {entry}")
