# AccuKnox — Django Trainee Assignment

**Candidate:** M Manikandan

A complete Django project (as required — not standalone Python files) that
answers both topics with runnable, conclusive proof code and automated tests.

## How to run

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python manage.py migrate
python manage.py run_assignment  # live demonstration of every answer
python manage.py test -v 2       # automated proofs (9 tests)
```

Expected demo output (thread ids will differ on your machine):

```text
Q1. Synchronous or asynchronous by default?
   before save
   receiver started
   receiver finished
   after save
   save() took 0.20s (receiver slept 0.20s)
   => SYNCHRONOUS: save() returned only after the receiver finished.

Q2. Same thread as the caller?
   caller thread id:   140123456789
   receiver thread id: 140123456789
   => YES: identical thread id, no new thread was created.

Q3. Same database transaction as the caller?
   inside transaction:  Item rows=1, receiver AuditLog rows=1
   after rollback:      Item rows=0, receiver AuditLog rows=0
   => YES: the receiver's row rolled back with the caller's row.

Topic 2. Rectangle class
   Rectangle(3, 5) iterated: [{'length': 3}, {'width': 5}]
```

## Topic 1 — Django Signals

The setup: `assignment/models.py` defines `Item` and `AuditLog`.
`assignment/signals.py` connects a `post_save` receiver to `Item` that
records the thread it ran on and writes an `AuditLog` row. The proofs live
in `assignment/tests.py` and in the `run_assignment` management command.

### Q1. Are Django signals synchronous or asynchronous by default?

**Answer: synchronous.** When a signal is sent, Django calls each receiver
inline, one after another, and the sending code continues only after every
receiver has returned. There is no background thread, queue, or event loop
involved by default.

**Proof** (`SignalQuestion1SynchronousTests`): a receiver that records
`"receiver started"`, sleeps 0.2 seconds, then records
`"receiver finished"` is connected to `Item`'s `post_save`. The caller
records `"before save"` and `"after save"` around `Item.objects.create(...)`.
The observed order is:

```text
before save → receiver started → receiver finished → after save
```

and `create()` takes at least 0.2s. If signals were asynchronous,
`"after save"` would appear before `"receiver finished"` and `create()`
would return almost immediately. To make work asynchronous you must opt in
yourself — for example with Celery, a thread, or `transaction.on_commit`
combined with a task queue.

### Q2. Do Django signals run in the same thread as the caller?

**Answer: yes.** Receivers execute in whichever thread sent the signal;
Django does not spawn a thread for them.

**Proof** (`SignalQuestion2SameThreadTests`): the receiver in
`signals.py` stores `threading.get_ident()` when it runs. The test captures
the caller's thread id before saving an `Item` and asserts the receiver's
thread id and thread name are identical to the caller's.

### Q3. Do Django signals run in the same database transaction as the caller?

**Answer: yes.** A receiver uses the same database connection as the
caller, so any database writes it makes belong to the caller's transaction:
they commit together and roll back together. (This is also why
`transaction.on_commit()` exists — for work that must happen only *after*
the surrounding transaction commits.)

**Proof** (`SignalQuestion3SameTransactionTests`, using
`TransactionTestCase` so real commits/rollbacks occur): inside
`transaction.atomic()`, an `Item` is created and the receiver writes its
`AuditLog` row — both rows are visible inside the transaction. The
transaction is then rolled back with `transaction.set_rollback(True)`, and
afterwards **both** rows are gone. If the receiver ran in a separate
transaction, its `AuditLog` row would have survived the rollback. A second
test confirms the positive case: without rollback, both rows commit.

One nuance: this describes the default behaviour on the same database
connection. If the caller is not inside `transaction.atomic()` and
autocommit is on, each query commits on its own — the receiver still shares
the caller's connection; there is simply no larger transaction to join.

## Topic 2 — Custom Classes in Python

`assignment/rectangle.py` defines `Rectangle`, initialised with
`length: int` and `width: int`. It implements `__iter__` as a generator,
so iterating an instance yields the length first and the width second,
each as a single-key dictionary, and the instance can be iterated
repeatedly:

```python
from assignment.rectangle import Rectangle

rectangle = Rectangle(3, 5)
list(rectangle)   # [{'length': 3}, {'width': 5}]

for entry in rectangle:
    print(entry)  # {'length': 3}  then  {'width': 5}
```

Non-integer values raise `TypeError`. Covered by `RectangleTests` in
`assignment/tests.py`.

## Project structure

```text
accuknox-django-assignment/
├── manage.py
├── requirements.txt
├── config/                  # project settings, urls, wsgi/asgi
└── assignment/
    ├── models.py            # Item, AuditLog
    ├── signals.py           # post_save receiver (connected in apps.py)
    ├── rectangle.py         # Topic 2: iterable Rectangle class
    ├── tests.py             # conclusive proof for every question
    ├── migrations/
    └── management/commands/
        └── run_assignment.py  # prints the live demonstration
```
