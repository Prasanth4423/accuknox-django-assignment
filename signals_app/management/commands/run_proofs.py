"""
Runs the proofs for all assignment questions.

Usage:
    python manage.py migrate
    python manage.py run_proofs
"""

import threading
import time

from django.core.management.base import BaseCommand
from django.db import transaction

from signals_app.models import Author, Book, SignalLog
from signals_app.rectangle import Rectangle


class Command(BaseCommand):
    help = "Run proofs for the AccuKnox Django Trainee assignment questions."

    def handle(self, *args, **options):
        author, _ = Author.objects.get_or_create(name="Prasanth")

        self.question_1(author)
        self.question_2(author)
        self.question_3(author)
        self.rectangle_demo()

    def question_1(self, author):
        print("\nQuestion 1: Synchronous or asynchronous?")
        print("Answer: Synchronous\n")

        start = time.time()
        print(f"Before save() : {time.time() - start:.1f}s")
        Book.objects.create(title="SyncTest", author=author)
        print(f"After save()  : {time.time() - start:.1f}s")

        print("\nReceiver slept 2 seconds and save() waited for it.")
        print("So signals run synchronously.")

    def question_2(self, author):
        print("\nQuestion 2: Same thread as the caller?")
        print("Answer: Yes\n")

        current = threading.current_thread()
        print(f"Caller thread   : {current.name} (id={threading.get_ident()})")
        Book.objects.create(title="ThreadTest", author=author)

        print("\nSame thread name and id in both.")
        print("So signals run in the caller's thread.")

    def question_3(self, author):
        print("\nQuestion 3: Same database transaction as the caller?")
        print("Answer: Yes\n")

        print(f"Before rollback: books={Book.objects.filter(title='TxTest').count()}, "
              f"logs={SignalLog.objects.count()}")
        try:
            with transaction.atomic():
                Book.objects.create(title="TxTest", author=author)
                raise RuntimeError("Deliberate rollback")
        except RuntimeError:
            pass
        print(f"After rollback : books={Book.objects.filter(title='TxTest').count()}, "
              f"logs={SignalLog.objects.count()}")

        print("\nBook and receiver's log row both disappeared.")
        print("So signals run in the caller's transaction.")

    def rectangle_demo(self):
        print("\nRectangle class:")
        rect = Rectangle(length=10, width=5)
        for item in rect:
            print(item)
