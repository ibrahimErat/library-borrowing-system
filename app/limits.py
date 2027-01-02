"""Limits that keep very large numbers from reaching SQLite (#55).

SQLite stores whole numbers only up to 2**63 - 1. A bigger value raises an
OverflowError, which showed as a 500 error page.
"""

# The largest whole number SQLite can store.
MAX_ID = 2**63 - 1

# A library does not own more copies of one title than this.
MAX_COPIES = 1000


def fits_in_sqlite(number):
    """True if the number can be stored and compared in SQLite."""
    return -(MAX_ID + 1) <= number <= MAX_ID
