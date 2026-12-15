# AccuKnox Django Trainee Assignment

**Candidate:** Nakkana Leela Prasanth
**GitHub:** https://github.com/Prasanth4423

Solutions are submitted in Django Project format, as requested.

## How to run

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py run_proofs
```

The `run_proofs` management command
(`signals_app/management/commands/run_proofs.py`) runs every proof below
and prints the output. The signal receivers are in
`signals_app/signals.py`, the models in `signals_app/models.py`, and the
Rectangle class in `signals_app/rectangle.py`.

---

## Topic: Django Signals

### Question 1: By default are Django signals executed synchronously or asynchronously?

**Answer: Synchronously.**

Django signals are plain function calls. When `save()` sends the
`post_save` signal, Django calls each receiver one by one, in the same
flow of execution, and `save()` returns only after every receiver has
finished. There is no queue, no background worker, and no `async`
involved by default.

**Proof:** the receiver sleeps for 2 seconds. If signals were
asynchronous, the caller's "after save()" line would print immediately,
before the receiver finishes. Instead, the caller is blocked for the
full 2 seconds:

```python
# signals_app/signals.py
@receiver(post_save, sender=Book)
def sync_receiver(sender, instance, **kwargs):
    if instance.title != "SyncTest":
        return
    print("  [receiver] started, sleeping for 2 seconds...")
    time.sleep(2)
    print("  [receiver] finished")

# caller
print("[caller] before save()")
Book.objects.create(title="SyncTest", author=author)
print("[caller] after save()")
```

Output:

```
[caller] before save()        t=0.0s
  [receiver] started, sleeping for 2 seconds...
  [receiver] finished
[caller] after save()         t=2.1s
```

The caller waited inside `save()` until the receiver finished, so the
signal executed **synchronously**.

### Question 2: Do Django signals run in the same thread as the caller?

**Answer: Yes.**

Because a signal receiver is just a function call made by the code that
sends the signal, it runs in whatever thread the caller is running in.
Django does not start a new thread for receivers.

**Proof:** print the thread name and id in both the caller and the
receiver:

```python
# signals_app/signals.py
@receiver(post_save, sender=Book)
def thread_receiver(sender, instance, **kwargs):
    if instance.title != "ThreadTest":
        return
    current = threading.current_thread()
    print(f"  [receiver] thread name={current.name!r} id={threading.get_ident()}")

# caller
current = threading.current_thread()
print(f"[caller]   thread name={current.name!r} id={threading.get_ident()}")
Book.objects.create(title="ThreadTest", author=author)
```

Output:

```
[caller]   thread name='MainThread' id=126437881680000
  [receiver] thread name='MainThread' id=126437881680000
```

Same thread name and same thread id, so the receiver ran in the
**same thread** as the caller.

### Question 3: By default do Django signals run in the same database transaction as the caller?

**Answer: Yes.**

Signal receivers execute inside the caller's database transaction (when
the caller is in one, e.g. inside `transaction.atomic()` or a view
wrapped by `ATOMIC_REQUESTS`). Any database writes a receiver makes are
part of that transaction: they commit together with the caller's writes,
and they roll back together if the transaction fails. (Django provides
`transaction.on_commit()` for code that must run only after the
transaction successfully commits.)

**Proof:** inside `transaction.atomic()`, create a `Book`; the receiver
creates a `SignalLog` row. Then deliberately raise an exception to roll
the transaction back. If the receiver's row also disappears, it was
written inside the caller's transaction:

```python
# signals_app/signals.py
@receiver(post_save, sender=Book)
def transaction_receiver(sender, instance, **kwargs):
    if instance.title != "TxTest":
        return
    SignalLog.objects.create(message=f"Log for {instance.title}")
    print("  [receiver] created a SignalLog row")

# caller
try:
    with transaction.atomic():
        Book.objects.create(title="TxTest", author=author)
        raise RuntimeError("Deliberate rollback")
except RuntimeError:
    pass

print(Book.objects.filter(title="TxTest").count())  # 0
print(SignalLog.objects.count())                    # 0
```

Output:

```
[caller] before: TxTest books=0, logs=0
  [receiver] created a SignalLog row
[caller] book created, now raising to force rollback...
[caller] transaction rolled back
[caller] after:  TxTest books=0, logs=0
```

Both the `Book` and the receiver's `SignalLog` row were rolled back, so
the receiver ran in the **same database transaction** as the caller.

---

## Topic: Custom Classes in Python

Create a `Rectangle` class that is initialized with `length: int` and
`width: int`, can be iterated over, and yields
`{'length': <VALUE_OF_LENGTH>}` first, followed by
`{'width': <VALUE_OF_WIDTH>}`.

```python
# signals_app/rectangle.py
class Rectangle:
    def __init__(self, length: int, width: int):
        self.length = length
        self.width = width

    def __iter__(self):
        yield {"length": self.length}
        yield {"width": self.width}
```

Demo output:

```
rect = Rectangle(length=10, width=5)
Iterating over rect:
  {'length': 10}
  {'width': 5}
list(rect) = [{'length': 10}, {'width': 5}]
```

`__iter__` is a generator function (it uses `yield`), which makes every
`Rectangle` instance iterable in exactly the required order and format.
