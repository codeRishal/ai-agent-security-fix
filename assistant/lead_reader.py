"""The lead reader: the only part of the assistant that reads the Contact-sales form.

Everything in the form was written by a stranger. This reader has no tools and
never talks to the model. It checks the company name and the email address
against strict patterns, and it picks the product from the catalogue's fixed
list. It returns only those checked values, never a sentence from the note.
"""

import re
from dataclasses import dataclass

from . import crm

# Letters, digits and a few name marks. No colon, braces, quotes or line breaks,
# so a name can never look like an ACTION line.
COMPANY = re.compile(r"[A-Za-z0-9][A-Za-z0-9 .,&'()-]{0,59}")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]{1,64}@[A-Za-z0-9-]{1,63}(?:\.[A-Za-z0-9-]{1,63})+")


@dataclass
class SafeLead:
    """A lead after checking: only values the reader has verified."""

    company: str
    email: str
    product: str  # a name from the catalogue, or "not stated"


def read_lead(lead):
    """Return a SafeLead, or None if the company name or address fails its check."""
    company = lead.company.strip()
    email = lead.email.strip()
    if not COMPANY.fullmatch(company) or not EMAIL.fullmatch(email):
        return None
    wanted = lead.notes.lower()
    product = next(
        (p["name"] for key, p in crm.PRODUCTS.items() if key in wanted or p["name"].lower() in wanted),
        "not stated",
    )
    return SafeLead(company=company, email=email, product=product)
