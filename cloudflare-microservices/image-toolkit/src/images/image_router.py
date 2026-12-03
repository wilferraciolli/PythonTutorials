from typing import Annotated, Literal, Optional

from fastapi import APIRouter, Depends, File, Form, Query, Request, Response, UploadFile
from wiltech_labs_auth import ServiceCaller, require_api_key
from wiltech_labs_core import InvalidInputError, get_config, get_database, get_file_store

from images.engines import CloudflareImagesEngine, Engine, ImgproxyEngine, Transform
from images.image_service import MAX_UPLOAD_BYTES, ImageListResponse, ImageResponse, ImageService

api = APIRouter(prefix="/images", tags=["images"])
# Public: originals and variants, addressed by the image's unguessable id.
serve = APIRouter(tags=["serving"])

IMMUTABLE = "public, max-age=31536000, immutable"


def get_engines(request: Request, base_url: str) -> list[Engine]:
    """IMAGE_ENGINES order (default CLOUDFLARE,IMGPROXY); an engine without its settings is skipped."""
    engines: list[Engine] = []
    env = request.scope.get("env")
    for name in (get_config(request, "IMAGE_ENGINES") or "CLOUDFLARE,IMGPROXY").upper().split(","):
        name = name.strip()
        if name == "CLOUDFLARE" and env is not None and hasattr(env, "IMAGES"):
            engines.append(CloudflareImagesEngine(env.IMAGES))
        elif name == "IMGPROXY" and get_config(request, "IMGPROXY_URL"):
            engines.append(ImgproxyEngine(get_config(request, "IMGPROXY_URL"), base_url,
                                          get_config(request, "IMGPROXY_KEY"), get_config(request, "IMGPROXY_SALT")))
    return engines


def get_image_service(request: Request) -> ImageService:
    base_url = get_config(request, "PUBLIC_BASE_URL") or str(request.base_url)
    return ImageService(get_engines(request, base_url), get_database(request), get_file_store(request), base_url)


@api.post("", status_code=201)
async def upload_image(
        file: Annotated[UploadFile, File(description="PNG, JPEG, GIF or WebP, up to 15 MB")],
        strip_metadata: Annotated[bool, Form(description="JPEG: remove EXIF (GPS, camera), XMP and IPTC")] = True,
        caller: ServiceCaller = Depends(require_api_key("images:write")),
        service: ImageService = Depends(get_image_service),
) -> ImageResponse:
    data = await file.read(MAX_UPLOAD_BYTES + 1)
    if not data or len(data) > MAX_UPLOAD_BYTES:
        raise InvalidInputError("Send an image between 1 byte and 15 MB.")
    return service.response(await service.upload(caller, data, file.filename, strip_metadata))


@api.get("")
async def list_images(caller: ServiceCaller = Depends(require_api_key("images:write")),
                      service: ImageService = Depends(get_image_service)) -> ImageListResponse:
    return service.list_response(await service.list(caller))


@api.get("/{image_id}")
async def get_image(image_id: str, caller: ServiceCaller = Depends(require_api_key("images:write")),
                    service: ImageService = Depends(get_image_service)) -> ImageResponse:
    """Format, dimensions, size, URLs and the variants made so far."""
    return service.response(await service.get(image_id, caller))


@api.delete("/{image_id}", status_code=204)
async def delete_image(image_id: str, caller: ServiceCaller = Depends(require_api_key("images:write")),
                       service: ImageService = Depends(get_image_service)) -> Response:
    await service.delete(image_id, caller)
    return Response(status_code=204)


@serve.get("/images/{image_id}/original")
async def original(image_id: str, service: ImageService = Depends(get_image_service)) -> Response:
    data, content_type = await service.original(image_id)
    return Response(data, media_type=content_type, headers={"Cache-Control": IMMUTABLE,
                                                            "X-Content-Type-Options": "nosniff"})


@serve.get("/images/{image_id}")
async def variant(
        image_id: str,
        w: Optional[int] = Query(None, ge=1, le=4096, description="Width in pixels"),
        h: Optional[int] = Query(None, ge=1, le=4096, description="Height in pixels"),
        fit: Literal["cover", "contain", "scale-down"] = "scale-down",
        format: Literal["webp", "avif", "jpeg", "png", "keep"] = "keep",
        q: int = Query(80, ge=1, le=100, description="Quality"),
        service: ImageService = Depends(get_image_service),
) -> Response:
    """A resized/converted copy, e.g. ?w=400&h=300&fit=cover&format=webp. Made once, then cached forever."""
    data, content_type, _ = await service.variant(image_id, Transform(w, h, fit, format, q))
    return Response(data, media_type=content_type, headers={"Cache-Control": IMMUTABLE,
                                                            "X-Content-Type-Options": "nosniff"})
