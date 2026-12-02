import asyncio
import logging
import os
import time
from contextlib import asynccontextmanager, suppress

from fastapi import FastAPI
from wiltech_labs_core import (
    EnvCORSMiddleware,
    health_router,
    register_error_handlers,
)

from admin import admin_router
from card_templates import card_template_router
from cards import card_router
from core.background import BackgroundConnection
from core.emails import get_app_email_sender
from deliveries import delivery_router
from deliveries.dispatcher import build_dispatcher
from privacy.retention import build_retention
from jobs import jobs_router
from media import media_router
from orders import order_router
from privacy import privacy_router
from users import me_router
from viewer import viewer_router

logger = logging.getLogger(__name__)

RETENTION_EVERY_SECONDS = 6 * 60 * 60


async def _dispatch_loop(interval: float) -> None:
    """Local runs only: send scheduled cards when they fall due."""
    connection = BackgroundConnection()
    last_retention = 0.0
    while True:
        await asyncio.sleep(interval)
        try:
            sent = await build_dispatcher(connection, get_app_email_sender(connection)).dispatch_due()
            if sent:
                logger.info("dispatched %d scheduled card(s)", sent)
            # Retention once every few hours is plenty.
            if time.monotonic() - last_retention > RETENTION_EVERY_SECONDS:
                last_retention = time.monotonic()
                result = await build_retention(connection).run()
                if result.cards_cleared or result.drafts_deleted or result.uploads_deleted:
                    logger.info("retention: %s", result)
        except Exception:  # noqa: BLE001 - keep the loop alive; the next tick retries
            logger.exception("scheduled card dispatch failed")


@asynccontextmanager
async def lifespan(_: FastAPI):
    # DISPATCH_INTERVAL_SECONDS > 0 turns the loop on (uvicorn/Docker). A
    # Worker has no long-running process: use POST /api/jobs/dispatch instead.
    interval = float(os.environ.get("DISPATCH_INTERVAL_SECONDS", "0") or 0)
    task = asyncio.create_task(_dispatch_loop(interval)) if interval > 0 else None
    try:
        yield
    finally:
        if task:
            task.cancel()
            with suppress(asyncio.CancelledError):
                await task


app = FastAPI(
    title="eCards API",
    description="3D animated greeting cards, designed by guests or signed-in users and sent by email",
    version="0.1.0",
    lifespan=lifespan,
)

register_error_handlers(app)

# The UI sends the Clerk token as `Authorization: Bearer …` and guests send
# `X-Guest-Token`; neither is a cookie, so credentials stay off.
app.add_middleware(EnvCORSMiddleware, default_origins="http://localhost:4200")

# Auth is per route, not per router: most routes take a signed-in user OR a
# guest (users.owner.get_owner), some are public (templates, the card
# viewer, media content), the webhook trusts Stripe's signature and admin
# routes need the ADMIN role.
app.include_router(health_router(), prefix="/api")
app.include_router(card_template_router.router, prefix="/api")
app.include_router(me_router.router, prefix="/api")
app.include_router(media_router.router, prefix="/api")
app.include_router(card_router.router, prefix="/api")
app.include_router(order_router.router, prefix="/api")
app.include_router(delivery_router.router, prefix="/api")
app.include_router(viewer_router.router, prefix="/api")
app.include_router(jobs_router.router, prefix="/api")
app.include_router(privacy_router.router, prefix="/api")
app.include_router(admin_router.router, prefix="/api")
