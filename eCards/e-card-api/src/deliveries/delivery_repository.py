from typing import Optional

from wiltech_labs_core import Database, Statement
from wiltech_labs_rest import to_db_datetime

from deliveries.enums import DeliveryStatus
from deliveries.models import DeliveryModel, ReplyModel


class DeliveryRepository:
    """One row per recipient of an order, plus the thank-you replies they send back."""

    def __init__(self, db: Database) -> None:
        self.db = db

    @staticmethod
    def insert_statement(model: DeliveryModel) -> Statement:
        return (
            "INSERT INTO deliveries (id, order_id, card_id, recipient_name, recipient_email, personal_message,"
            " scheduled_at, status, view_token) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                model.id,
                model.order_id,
                model.card_id,
                model.recipient_name,
                model.recipient_email,
                model.personal_message,
                to_db_datetime(model.scheduled_at),
                model.status.value,
                model.view_token,
            ),
        )

    async def get_by_id(self, delivery_id: str) -> Optional[DeliveryModel]:
        row = await self.db.fetch_one("SELECT * FROM deliveries WHERE id = ?", (delivery_id,))
        return DeliveryModel(**row) if row else None

    async def get_by_token(self, view_token: str) -> Optional[DeliveryModel]:
        row = await self.db.fetch_one("SELECT * FROM deliveries WHERE view_token = ?", (view_token,))
        return DeliveryModel(**row) if row else None

    async def get_by_order(self, order_id: str) -> list[DeliveryModel]:
        rows = await self.db.fetch_all(
            "SELECT * FROM deliveries WHERE order_id = ? ORDER BY recipient_name",
            (order_id,),
        )
        return [DeliveryModel(**row) for row in rows]

    async def get_by_orders(self, order_ids: list[str]) -> dict[str, list[DeliveryModel]]:
        if not order_ids:
            return {}
        placeholders = ", ".join("?" for _ in order_ids)
        rows = await self.db.fetch_all(
            f"SELECT * FROM deliveries WHERE order_id IN ({placeholders}) ORDER BY scheduled_at, recipient_name",
            tuple(order_ids),
        )
        grouped: dict[str, list[DeliveryModel]] = {order_id: [] for order_id in order_ids}
        for row in rows:
            grouped[row["order_id"]].append(DeliveryModel(**row))
        return grouped

    async def get_by_owner(self, owner_key: str) -> list[DeliveryModel]:
        rows = await self.db.fetch_all(
            "SELECT d.* FROM deliveries d JOIN orders o ON o.id = d.order_id"
            " WHERE o.owner_key = ? AND d.status != ? ORDER BY d.scheduled_at DESC",
            (owner_key, DeliveryStatus.PENDING_PAYMENT.value),
        )
        return [DeliveryModel(**row) for row in rows]

    async def get_due(self, now_iso: str, limit: int) -> list[DeliveryModel]:
        rows = await self.db.fetch_all(
            "SELECT * FROM deliveries WHERE status = ? AND scheduled_at <= ? ORDER BY scheduled_at LIMIT ?",
            (DeliveryStatus.SCHEDULED.value, now_iso, limit),
        )
        return [DeliveryModel(**row) for row in rows]

    async def claim(self, delivery_id: str) -> bool:
        """SCHEDULED -> SENDING, only if still SCHEDULED, so two dispatcher runs never send twice."""
        row = await self.db.execute_returning(
            "UPDATE deliveries SET status = ?, attempts = attempts + 1 WHERE id = ? AND status = ? RETURNING id",
            (DeliveryStatus.SENDING.value, delivery_id, DeliveryStatus.SCHEDULED.value),
        )
        return row is not None

    async def mark_sent(self, delivery_id: str, sent_at: str) -> None:
        await self.db.execute(
            "UPDATE deliveries SET status = ?, sent_at = ?, last_error = NULL WHERE id = ?",
            (DeliveryStatus.SENT.value, sent_at, delivery_id),
        )

    async def mark_attempt_failed(self, delivery_id: str, error: str, give_up: bool) -> None:
        status = DeliveryStatus.FAILED if give_up else DeliveryStatus.SCHEDULED
        await self.db.execute(
            "UPDATE deliveries SET status = ?, last_error = ? WHERE id = ?",
            (status.value, error[:500], delivery_id),
        )

    async def mark_opened(self, delivery_id: str, opened_at: str) -> None:
        await self.db.execute(
            "UPDATE deliveries SET opened_at = ? WHERE id = ? AND opened_at IS NULL",
            (opened_at, delivery_id),
        )

    @staticmethod
    def schedule_paid_statement(order_id: str) -> Statement:
        return (
            "UPDATE deliveries SET status = ? WHERE order_id = ? AND status = ?",
            (DeliveryStatus.SCHEDULED.value, order_id, DeliveryStatus.PENDING_PAYMENT.value),
        )

    @staticmethod
    def cancel_unsent_statement(order_id: str) -> Statement:
        return (
            "UPDATE deliveries SET status = ? WHERE order_id = ? AND status IN (?, ?)",
            (
                DeliveryStatus.CANCELLED.value,
                order_id,
                DeliveryStatus.PENDING_PAYMENT.value,
                DeliveryStatus.SCHEDULED.value,
            ),
        )

    async def set_status(self, delivery_id: str, status: DeliveryStatus) -> None:
        await self.db.execute("UPDATE deliveries SET status = ? WHERE id = ?", (status.value, delivery_id))

    async def revoke(self, delivery_id: str) -> bool:
        """SENT -> REVOKED: the recipient's link stops working."""
        row = await self.db.execute_returning(
            "UPDATE deliveries SET status = ? WHERE id = ? AND status = ? RETURNING id",
            (DeliveryStatus.REVOKED.value, delivery_id, DeliveryStatus.SENT.value),
        )
        return row is not None

    async def block_scheduled(self, recipient_email: str, sender_email: Optional[str]) -> None:
        """Stop cards not sent yet to this recipient: from one sender, or from everyone when None."""
        sql = "UPDATE deliveries SET status = ? WHERE status = ? AND LOWER(recipient_email) = ?"
        params: tuple = (DeliveryStatus.BLOCKED.value, DeliveryStatus.SCHEDULED.value, recipient_email.lower())
        if sender_email is not None:
            sql += " AND order_id IN (SELECT id FROM orders WHERE LOWER(sender_email) = ?)"
            params = (*params, sender_email.lower())
        await self.db.execute(sql, params)

    async def get_by_owner_for_export(self, owner_key: str) -> list[DeliveryModel]:
        rows = await self.db.fetch_all(
            "SELECT d.* FROM deliveries d JOIN orders o ON o.id = d.order_id WHERE o.owner_key = ?"
            " ORDER BY d.scheduled_at",
            (owner_key,),
        )
        return [DeliveryModel(**row) for row in rows]

    async def cancel(self, delivery_id: str) -> bool:
        row = await self.db.execute_returning(
            "UPDATE deliveries SET status = ? WHERE id = ? AND status = ? RETURNING id",
            (DeliveryStatus.CANCELLED.value, delivery_id, DeliveryStatus.SCHEDULED.value),
        )
        return row is not None

    # --- replies ------------------------------------------------------------

    async def add_reply(self, model: ReplyModel) -> ReplyModel:
        await self.db.execute(
            "INSERT INTO replies (id, delivery_id, message, created_date) VALUES (?, ?, ?, ?)",
            (model.id, model.delivery_id, model.message, to_db_datetime(model.created_date)),
        )
        return model

    async def count_replies(self, delivery_id: str) -> int:
        row = await self.db.fetch_one("SELECT COUNT(*) AS n FROM replies WHERE delivery_id = ?", (delivery_id,))
        return int(row["n"]) if row else 0

    async def get_replies(self, delivery_ids: list[str]) -> dict[str, list[ReplyModel]]:
        if not delivery_ids:
            return {}
        placeholders = ", ".join("?" for _ in delivery_ids)
        rows = await self.db.fetch_all(
            f"SELECT * FROM replies WHERE delivery_id IN ({placeholders}) ORDER BY created_date",
            tuple(delivery_ids),
        )
        grouped: dict[str, list[ReplyModel]] = {delivery_id: [] for delivery_id in delivery_ids}
        for row in rows:
            grouped[row["delivery_id"]].append(ReplyModel(**row))
        return grouped
