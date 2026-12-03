from typing import Optional

from wiltech_labs_core import Database

from card_templates.enums import Occasion, TemplateCategory
from card_templates.models import CardTemplateModel


class CardTemplateRepository:
    def __init__(self, db: Database) -> None:
        self.db = db

    async def get_all(
        self,
        category: Optional[TemplateCategory] = None,
        occasion: Optional[Occasion] = None,
        include_unpublished: bool = False,
    ) -> list[CardTemplateModel]:
        clauses, params = [], []
        if not include_unpublished:
            clauses.append("is_published = 1")
        if occasion is not None:
            clauses.append("occasion = ?")
            params.append(occasion.value)
        if category is not None:
            clauses.append("category = ?")
            params.append(category.value)

        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        rows = await self.db.fetch_all(
            f"SELECT * FROM card_templates {where} ORDER BY sort_order, name",
            tuple(params),
        )
        return [CardTemplateModel(**row) for row in rows]

    async def get_by_id(self, template_id: str) -> Optional[CardTemplateModel]:
        row = await self.db.fetch_one("SELECT * FROM card_templates WHERE id = ?", (template_id,))
        return CardTemplateModel(**row) if row else None

    async def update(
        self,
        template_id: str,
        is_published: Optional[bool] = None,
        price_gbp_minor: Optional[int] = None,
        price_eur_minor: Optional[int] = None,
    ) -> Optional[CardTemplateModel]:
        """Change only the arguments that are not None."""
        updatable = {
            key: value
            for key, value in (
                ("is_published", None if is_published is None else int(is_published)),
                ("price_gbp_minor", price_gbp_minor),
                ("price_eur_minor", price_eur_minor),
            )
            if value is not None
        }
        if updatable:
            set_clause = ", ".join(f"{key} = ?" for key in updatable)
            await self.db.execute(
                f"UPDATE card_templates SET {set_clause} WHERE id = ?",
                (*updatable.values(), template_id),
            )
        return await self.get_by_id(template_id)
