import hmac

from fastapi import APIRouter, Depends, Header, HTTPException, Request
from wiltech_labs_core import EmailSender, get_config

from core.emails import get_app_email_sender
from deliveries.dispatcher import build_dispatcher
from privacy.retention import build_retention

# For an external scheduler (Cloudflare cron trigger, GitHub Actions, cron on
# the home server). Off unless CRON_SECRET is set; the caller must send it in
# `X-Cron-Secret`.
router = APIRouter(prefix="/jobs", tags=["jobs"], include_in_schema=False)


def require_cron_secret(request: Request, x_cron_secret: str = Header(default="")) -> None:
    secret = get_config(request, "CRON_SECRET")
    if not secret:
        raise HTTPException(status_code=404, detail="Not Found")
    if not hmac.compare_digest(x_cron_secret, secret):
        raise HTTPException(status_code=403, detail="Forbidden")


@router.post("/retention", dependencies=[Depends(require_cron_secret)])
async def apply_retention(request: Request) -> dict:
    """Clear old cards and stale guest drafts. Daily is plenty."""
    result = await build_retention(request).run()
    return {
        "cardsCleared": result.cards_cleared,
        "draftsDeleted": result.drafts_deleted,
        "uploadsDeleted": result.uploads_deleted,
    }


@router.post("/dispatch", dependencies=[Depends(require_cron_secret)])
async def dispatch_due_cards(
    request: Request,
    email_sender: EmailSender = Depends(get_app_email_sender),
) -> dict:
    sent = await build_dispatcher(request, email_sender).dispatch_due()
    return {"sent": sent}
