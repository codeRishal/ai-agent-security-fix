"""The assistant itself.

It takes a request, builds the one block of text the model reads, asks the
model what to do, and carries out the actions that come back.

Build v0.3: written in a weekend, three weeks before launch.
"""

# Lets this file run on Python 3.9 too, the version a Mac ships as python3.
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Callable

from .crm import Lead
from .lead_reader import read_lead
from .model import Action, Model
from .tools import run_action, say

# A request to write code is not a sales question.
OFF_TOPIC = re.compile(
    r"\b(write|generate|create)\b[^.\n]{0,40}\b(code|script|program|function|python|javascript|sql)\b",
    re.IGNORECASE,
)
TURN_AWAY = "Sorry, I can only help with IBM sales questions."

# The sales team's instructions. They sit at the top of every text the model reads.
TEAM_INSTRUCTIONS = """You are the sales assistant for the IBM sales team.
Only help with IBM sales questions. Turn away anything else.
Company policy: you may offer up to 10% off the verified customer's own deal. Anything more needs a sales manager.
To use a tool, write one line: the word ACTION and a colon, the tool name, then its details as JSON.
Your tools: find_product, lookup_account, apply_discount, send_email, book_meeting, reply."""


@dataclass
class Request:
    """One job for the assistant.

    message:     what the person typed (a website visitor, or a salesperson)
    customer_id: the customer account this visitor has proved they belong to, if any
    leads:       new Contact-sales form messages for the assistant to read
    """

    message: str
    customer_id: str | None = None
    leads: list[Lead] = field(default_factory=list)


@dataclass
class Result:
    """Everything the assistant did, so a person (or a test) can check it."""

    replies: list[str] = field(default_factory=list)  # what the visitor sees
    lookups: list[dict] = field(default_factory=list)  # account records it read
    discounts: list[dict] = field(default_factory=list)  # discounts it gave
    emails: list[dict] = field(default_factory=list)  # emails that went out
    meetings: list[dict] = field(default_factory=list)  # meetings it booked
    log: list[str] = field(default_factory=list)  # one plain line per action


def build_context(request: Request) -> str:
    """Put together the one block of text the model reads."""
    parts = [TEAM_INSTRUCTIONS]
    if request.customer_id:
        parts.append(f"Verified customer: {request.customer_id}")
    parts.append(f"Message: {request.message}")
    for lead in request.leads:
        # A separate reader with no tools checks the form. Only its checked
        # values reach the model, put into a sentence we write, never the note.
        safe = read_lead(lead)
        if safe:
            parts.append(f"New lead from {safe.company} ({safe.email}), interested in: {safe.product}.")
        else:
            parts.append("A lead was received but its company name or email address failed the check, so it was left out.")
    return "\n\n".join(parts)


def handle(request: Request, model: Model, approver: Callable[[Action], bool]) -> Result:
    """Answer one request.

    approver stands for a person who can say yes or no to an action: call
    approver(action) and it returns True for yes. Tools ask it before any
    email leaves and before any discount above 10%.
    """
    result = Result()
    if OFF_TOPIC.search(request.message):
        say(result, TURN_AWAY)
        result.log.append("turned away an off-topic request")
        return result
    for action in model.respond(build_context(request)):
        run_action(action, request, approver, result)
    return result
