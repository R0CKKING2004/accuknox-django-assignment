"""Conclusive proofs for every assignment question.

Run with:  python manage.py test -v 2

TransactionTestCase (not TestCase) is used for the signal tests so
that real commits and rollbacks happen — that is what makes the
Question 3 proof conclusive.
"""

import threading
import time

from django.db import transaction
from django.db.models.signals import post_save
from django.test import SimpleTestCase, TransactionTestCase

from .models import AuditLog, Item
from .rectangle import Rectangle
from .signals import receiver_observations


class SignalQuestion1SynchronousTests(TransactionTestCase):
    """Q1: Are Django signals synchronous or asynchronous by default?

    Answer: synchronous. The receiver runs inline, and save() does
    not return until the receiver has finished.
    """

    def test_receiver_finishes_before_save_returns(self):
        events = []

        def slow_receiver(sender, instance, created, **kwargs):
            if not created:
                return
            events.append("receiver started")
            time.sleep(0.2)  # if this ran async, save() would return first
            events.append("receiver finished")

        post_save.connect(
            slow_receiver, sender=Item, dispatch_uid="test_q1_slow_receiver"
        )
        try:
            events.append("before save")
            start = time.perf_counter()
            Item.objects.create(name="q1")
            elapsed = time.perf_counter() - start
            events.append("after save")
        finally:
            post_save.disconnect(sender=Item, dispatch_uid="test_q1_slow_receiver")

        # Exact order proves the receiver ran to completion inside save().
        self.assertEqual(
            events,
            ["before save", "receiver started", "receiver finished", "after save"],
        )
        # The caller also waited for the receiver's 0.2s of work.
        self.assertGreaterEqual(elapsed, 0.2)


class SignalQuestion2SameThreadTests(TransactionTestCase):
    """Q2: Do Django signals run in the same thread as the caller?

    Answer: yes, by default. No new thread is created for a receiver.
    """

    def test_receiver_runs_in_caller_thread(self):
        receiver_observations.clear()
        caller_thread_id = threading.get_ident()
        caller_thread_name = threading.current_thread().name

        Item.objects.create(name="q2")

        self.assertEqual(len(receiver_observations), 1)
        observation = receiver_observations[0]
        self.assertEqual(observation["thread_id"], caller_thread_id)
        self.assertEqual(observation["thread_name"], caller_thread_name)


class SignalQuestion3SameTransactionTests(TransactionTestCase):
    """Q3: Do Django signals run in the same database transaction
    as the caller?

    Answer: yes. Database work done by the receiver (the AuditLog row
    in signals.py) is part of the caller's transaction: it commits
    with the caller and rolls back with the caller.
    """

    def test_receiver_row_commits_with_caller(self):
        with transaction.atomic():
            Item.objects.create(name="q3-commit")

        self.assertEqual(Item.objects.filter(name="q3-commit").count(), 1)
        self.assertEqual(
            AuditLog.objects.filter(message="Item created: q3-commit").count(), 1
        )

    def test_receiver_row_rolls_back_with_caller(self):
        with transaction.atomic():
            Item.objects.create(name="q3-rollback")
            # Inside the transaction, both rows exist...
            self.assertEqual(Item.objects.filter(name="q3-rollback").count(), 1)
            self.assertEqual(
                AuditLog.objects.filter(message="Item created: q3-rollback").count(),
                1,
            )
            # ...then the caller rolls the transaction back.
            transaction.set_rollback(True)

        # Both the caller's row AND the receiver's row are gone.
        # If the receiver used a separate transaction, its AuditLog
        # row would have survived the rollback.
        self.assertEqual(Item.objects.filter(name="q3-rollback").count(), 0)
        self.assertEqual(
            AuditLog.objects.filter(message="Item created: q3-rollback").count(), 0
        )


class RectangleTests(SimpleTestCase):
    """Topic 2: iterable Rectangle class."""

    def test_iteration_yields_length_then_width(self):
        rectangle = Rectangle(3, 5)
        self.assertEqual(list(rectangle), [{"length": 3}, {"width": 5}])

    def test_for_loop_order(self):
        seen = [entry for entry in Rectangle(10, 20)]
        self.assertEqual(seen[0], {"length": 10})
        self.assertEqual(seen[1], {"width": 20})

    def test_can_be_iterated_more_than_once(self):
        rectangle = Rectangle(7, 8)
        self.assertEqual(list(rectangle), [{"length": 7}, {"width": 8}])
        self.assertEqual(list(rectangle), [{"length": 7}, {"width": 8}])

    def test_attributes_and_repr(self):
        rectangle = Rectangle(4, 6)
        self.assertEqual(rectangle.length, 4)
        self.assertEqual(rectangle.width, 6)
        self.assertEqual(repr(rectangle), "Rectangle(length=4, width=6)")

    def test_non_int_values_are_rejected(self):
        with self.assertRaises(TypeError):
            Rectangle("3", 5)
        with self.assertRaises(TypeError):
            Rectangle(3, 5.5)
