import hmac

from fastapi import APIRouter, Depends, Header, HTTPException, Request
from wiltech_labs_core import EmailSender, get_config

from core.emails import get_app_email_sender

from deliveries.dispatcher import build_dispatcher

# For an external scheduler (Cloudflare cron trigger, GitHub Actions, cron on
# the home server). Off unless CRON_SECRET is set; the caller must send it in
# `X-Cron-Secret`.
router = APIRouter(prefix="/jobs", tags=["jobs"], include_in_schema=False)


@router.post("/dispatch")
async def dispatch_due_cards(
    request: Request,
    x_cron_secret: str = Header(default=""),
    email_sender: EmailSender = Depends(get_app_email_sender),
) -> dict:
    secret = get_config(request, "CRON_SECRET")
    if not secret:
        raise HTTPException(status_code=404, detail="Not Found")
    if not hmac.compare_digest(x_cron_secret, secret):
        raise HTTPException(status_code=403, detail="Forbidden")

    sent = await build_dispatcher(request, email_sender).dispatch_due()
    return {"sent": sent}
