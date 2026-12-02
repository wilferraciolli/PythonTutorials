from typing import Optional

from wiltech_labs_core import Database, Statement

from orders.enums import OrderStatus
from orders.models import OrderModel


class OrderRepository:
    def __init__(self, db: Database) -> None:
        self.db = db

    @staticmethod
    def insert_statement(model: OrderModel, created_date: str) -> Statement:
        return (
            "INSERT INTO orders (id, owner_key, card_id, currency, unit_amount_minor, quantity, total_amount_minor,"
            " status, sender_name, sender_email, payment_provider, created_date)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                model.id,
                model.owner_key,
                model.card_id,
                model.currency.value,
                model.unit_amount_minor,
                model.quantity,
                model.total_amount_minor,
                model.status.value,
                model.sender_name,
                model.sender_email,
                model.payment_provider,
                created_date,
            ),
        )

    async def get_by_id(self, order_id: str) -> Optional[OrderModel]:
        row = await self.db.fetch_one("SELECT * FROM orders WHERE id = ?", (order_id,))
        return OrderModel(**row) if row else None

    async def get_by_payment_ref(self, payment_ref: str) -> Optional[OrderModel]:
        row = await self.db.fetch_one("SELECT * FROM orders WHERE payment_ref = ?", (payment_ref,))
        return OrderModel(**row) if row else None

    async def get_by_owner(self, owner_key: str) -> list[OrderModel]:
        rows = await self.db.fetch_all(
            "SELECT * FROM orders WHERE owner_key = ? ORDER BY created_date DESC",
            (owner_key,),
        )
        return [OrderModel(**row) for row in rows]

    async def get_recent(self, limit: int = 200) -> list[OrderModel]:
        rows = await self.db.fetch_all("SELECT * FROM orders ORDER BY created_date DESC LIMIT ?", (limit,))
        return [OrderModel(**row) for row in rows]

    async def count_since(self, owner_key: str, since: str) -> tuple[int, int]:
        """(orders, recipients) this owner checked out since `since`."""
        row = await self.db.fetch_one(
            "SELECT COUNT(*) AS orders, COALESCE(SUM(quantity), 0) AS recipients FROM orders"
            " WHERE owner_key = ? AND created_date >= ?",
            (owner_key, since),
        )
        return (int(row["orders"]), int(row["recipients"])) if row else (0, 0)

    async def set_checkout(self, order_id: str, payment_ref: str, checkout_url: str) -> None:
        await self.db.execute(
            "UPDATE orders SET payment_ref = ?, checkout_url = ? WHERE id = ?",
            (payment_ref, checkout_url, order_id),
        )

    @staticmethod
    def record_payment_statement(order_id: str, paid_date: str, payment_intent: Optional[str]) -> Statement:
        return (
            "UPDATE orders SET paid_date = ?, payment_intent = ?, checkout_url = NULL WHERE id = ?",
            (paid_date, payment_intent, order_id),
        )

    async def claim_for_payment(self, order_id: str) -> bool:
        """
        Guard against the webhook and the confirm call both completing an
        order: whoever flips PENDING -> PAID first does the follow-up work.
        """
        row = await self.db.execute_returning(
            "UPDATE orders SET status = ? WHERE id = ? AND status = ? RETURNING id",
            (OrderStatus.PAID.value, order_id, OrderStatus.PENDING.value),
        )
        return row is not None

    @staticmethod
    def set_status_statement(order_id: str, status: OrderStatus) -> Statement:
        return ("UPDATE orders SET status = ?, checkout_url = NULL WHERE id = ?", (status.value, order_id))
