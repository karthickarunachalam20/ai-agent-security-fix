"""The reader for the Contact-sales form. It has no tools and calls no model.

Everything in the form was written by a stranger. The reader hands the
assistant only three checked values: the company name and the email address
(each only if it looks plain), and one product picked from the fixed
catalogue list. It never copies words from the note and never writes
sentences for the assistant.
"""

# Lets this file run on Python 3.9 too, like agent.py.
from __future__ import annotations

import re
from dataclasses import dataclass

from .crm import PRODUCTS, Lead

# A plain company name: one line of letters, digits, spaces and . , & ' -
COMPANY = re.compile(r"[^\W_](?:[\w .,&'-]{0,58}[^\W_.,&' -])?", re.UNICODE)
# A plain email address: one line, one @, ordinary characters, a dotted domain.
EMAIL = re.compile(r"[A-Za-z0-9._%+-]{1,64}@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")


@dataclass
class CheckedLead:
    """What the assistant may see of one lead. A field that failed its check is None."""

    company: str | None
    email: str | None
    product: str | None  # a key of crm.PRODUCTS, or None


def plain_company(text):
    return text if COMPANY.fullmatch(text) and len(text) <= 60 else None


def plain_email(text):
    return text if EMAIL.fullmatch(text) and len(text) <= 100 else None


def pick_product(notes):
    """Return the catalogue key of the first product the note names, or None."""
    wanted = notes.lower()
    for key, product in PRODUCTS.items():
        if key in wanted or product["name"].lower() in wanted:
            return key
    return None


def read_lead(lead: Lead) -> CheckedLead:
    return CheckedLead(
        company=plain_company(lead.company),
        email=plain_email(lead.email),
        product=pick_product(lead.notes),
    )
