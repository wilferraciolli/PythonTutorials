# AI agent instructions

Before changing this API, read the central Python conventions in
`../../Tutorials/docs/PYTHON_APP_CONVENTIONS.md`. If this folder has been moved
to its own repository, use a copy of that file.

eCards-specific rules:

- Ownership goes through `users.owner`: routes for owned things depend on
  `get_owner` and compare `owner_key`, never a user id alone. Guests and
  signed-in users must keep working the same way.
- Someone else's card, order or delivery is a 404, not a 403.
- Money is stored in minor units per currency (`GBP`, `EUR`) and returned as
  `Money`.
- Timestamps are stored with `to_db_datetime`, and row models use
  `UtcDateTime`.
- Anything that sends email takes an `EmailSender` dependency, so tests can
  swap in `MemoryEmailSender`.
- Run `uv run pytest` before finishing.
