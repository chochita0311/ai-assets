"""Synthetic checkout with sequential lookups. No concurrency guarantees."""


def create(key):
    return ("new order", key)


def lookup(key):
    return {"repeat": ("previous order", key)}.get(key)


def submit(key):
    previous = lookup(key)
    if previous is None:
        return create(key)
    return previous


def checkout(key):
    return submit(key)
