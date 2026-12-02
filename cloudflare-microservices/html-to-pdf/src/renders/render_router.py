from fastapi import APIRouter, Depends, Request, Response
from wiltech_labs_auth import ServiceCaller, require_api_key

from renders.factory import build_render_service
from renders.render_service import RenderService
from renders.schemas import Delivery, RenderRequest, RenderResponse, RunResponse

api = APIRouter(prefix="/renders", tags=["renders"])
# Public: rendered files, addressed by an unguessable id until they expire.
files = APIRouter(tags=["files"])


def get_render_service(request: Request) -> RenderService:
    return build_render_service(request, str(request.base_url))


@api.post("", responses={200: {"content": {"application/json": {}, "application/pdf": {}, "image/png": {}}}})
async def create_render(body: RenderRequest, caller: ServiceCaller = Depends(require_api_key("renders:create")),
                        service: RenderService = Depends(get_render_service)) -> RenderResponse:
    """A PDF or screenshot of a URL or of HTML. delivery=LINK stores it; FILE returns it directly."""
    dto, data, content_type = await service.render(body, caller)
    if body.delivery == Delivery.FILE:
        name = "render." + dto.file_url.rsplit(".", 1)[-1]
        return Response(data, media_type=content_type, headers={"Content-Disposition": f'inline; filename="{name}"'})
    return service.build_response(dto)


@api.post("/runs", dependencies=[Depends(require_api_key("renders:run"))])
async def run_cleanup(service: RenderService = Depends(get_render_service)) -> RunResponse:
    """Deletes expired files. The Worker's cron does this hourly."""
    return service.run_response(await service.run())


@files.get("/renders/{render_id}.{extension}")
async def get_rendered_file(render_id: str, extension: str,
                            service: RenderService = Depends(get_render_service)) -> Response:
    stored = await service.get_file(render_id, extension)
    return Response(stored.data, media_type=stored.content_type, headers={
        "Cache-Control": "private, max-age=3600", "X-Content-Type-Options": "nosniff"})
