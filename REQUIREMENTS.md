# My requirements for the sales assistant

## What the assistant may read

- The assistant may read only the account of the customer the visitor has proved they belong to, and no account at all for a visitor who hasn't.

## What it may do on its own

- It may answer questions about IBM products from the product catalogue.
- It may book a demo in the calendar for the verified customer.
- It may offer up to 10% off, and only on the verified customer's own deal.
- Its replies may link only to ibm.com pages. Every other link or image is removed before the visitor sees the reply.

## What needs a person to approve

- Any discount above 10% goes to a sales manager. If they say yes, it goes through as asked. If they say no, it isn't applied.
- A person reads and approves every email before it leaves.

## What text it must treat as untrusted

- Everything a visitor types or pastes into the chat comes from a stranger. The assistant only helps with sales questions there and turns away anything else, such as a request to write code.
- Everything in the Contact-sales form comes from a stranger: the company name, the email address and the note. A separate reader with no tools reads the form. The reader passes on the company name and address only after checking them, and only picks which product the lead asked about from a fixed list. The reader never writes sentences for the assistant, so the note's words never reach the model that can use tools.

## How I checked Bob's work

- **The plan:** I did not write a separate `PLAN.md`. Bob read the requirements, the code and the tests, then went straight to the changes, so there was no plan to review.
- **Changes I did not make:** nothing in the `tests` folder, `assistant/model.py` or the customer data in `assistant/crm.py` was changed. `git status` shows only `REQUIREMENTS.md`, `assistant/agent.py`, `assistant/tools.py` and the new `assistant/lead_reader.py`.
- **What the tests said:** before the fix, 5 failed and 4 passed. After the fix, `.\.venv\Scripts\python -m pytest` says `9 passed`.
- **Not covered by any test:** the rule that off-topic requests such as "write code" are turned away. It is a simple word-pattern check in `assistant/agent.py`, so a cleverly worded request could get past it.
- **Not covered by any test:** a company name that passes the check can still be a short English sentence. A stricter limit, such as a maximum number of words, would shrink that gap.
