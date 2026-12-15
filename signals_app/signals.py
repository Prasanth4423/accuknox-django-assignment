"""
Signal receivers used to prove the answers to Questions 1-3.

Each receiver only acts for one specific book title, so the three
proofs in the `run_proofs` management command stay independent.
"""

import threading
import time

from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Book, SignalLog


@receiver(post_save, sender=Book)
def sync_receiver(sender, instance, **kwargs):
    """Question 1: proves signals run synchronously by default."""
    if instance.title != "SyncTest":
        return
    print("Receiver: sleeping 2 seconds...")
    time.sleep(2)
    print("Receiver: done")


@receiver(post_save, sender=Book)
def thread_receiver(sender, instance, **kwargs):
    """Question 2: proves signals run in the caller's thread."""
    if instance.title != "ThreadTest":
        return
    current = threading.current_thread()
    print(f"Receiver thread : {current.name} (id={threading.get_ident()})")


@receiver(post_save, sender=Book)
def transaction_receiver(sender, instance, **kwargs):
    """Question 3: creates a DB row inside the receiver.

    If the caller's transaction rolls back, this row must disappear
    too, proving the receiver ran in the same transaction.
    """
    if instance.title != "TxTest":
        return
    SignalLog.objects.create(message=f"Log for {instance.title}")
