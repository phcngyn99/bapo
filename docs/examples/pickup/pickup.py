"""Illustrative single-store pickup orders."""


def can_cancel(state):
    """RULE-002 permits buyer cancellation only before packing starts."""
    return state == "placed"
