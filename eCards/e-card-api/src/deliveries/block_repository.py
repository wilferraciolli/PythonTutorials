from wiltech_labs_core import Database

ALL_SENDERS = "*"


class BlockRepository:
    """
    Recipients who asked not to get cards: from one sender, or from anyone
    (`ALL_SENDERS`). Emails are compared lower-cased.
    """

    def __init__(self, db: Database) -> None:
        self.db = db

    async def block(self, recipient_email: str, sender_email: str, created_date: str) -> None:
        await self.db.execute(
            "INSERT OR IGNORE INTO email_blocks (recipient_email, sender_email, created_date) VALUES (?, ?, ?)",
            (recipient_email.lower(), sender_email.lower(), created_date),
        )

    async def blocked_recipients(self, recipient_emails: list[str], sender_email: str) -> set[str]:
        """Which of these recipients have blocked this sender (or everyone)."""
        emails = [email.lower() for email in recipient_emails]
        if not emails:
            return set()
        placeholders = ", ".join("?" for _ in emails)
        rows = await self.db.fetch_all(
            f"SELECT recipient_email FROM email_blocks WHERE recipient_email IN ({placeholders})"
            " AND sender_email IN (?, ?)",
            (*emails, sender_email.lower(), ALL_SENDERS),
        )
        return {row["recipient_email"] for row in rows}

    async def is_blocked(self, recipient_email: str, sender_email: str) -> bool:
        return bool(await self.blocked_recipients([recipient_email], sender_email))
