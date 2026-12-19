"""Synthetic checkout before a repeat-order check."""


def create(key):
    return ("new order", key)


def submit(key):
    return create(key)


def checkout(key):
    return submit(key)
