import httpx
from fastapi import APIRouter, Depends, Request
from fastapi.responses import Response

from auth.models import TokenPayload
from auth.rbac import require_permission
from config import get_settings

router = APIRouter()


async def _proxy_request(
    upstream_url: str,
    path: str,
    request: Request,
    token: TokenPayload,
) -> httpx.Response:
    query = str(request.url.query)
    url = f"{upstream_url.rstrip('/')}/{path.lstrip('/')}"
    if query:
        url = f"{url}?{query}"
    headers = {k: v for k, v in request.headers.items() if k.lower() not in ("host",)}
    headers["X-User-Id"] = token.sub
    headers["X-User-Role"] = token.role
    body = await request.body()
    async with httpx.AsyncClient() as client:
        return await client.request(
            method=request.method,
            url=url,
            headers=headers,
            content=body,
            timeout=60.0,
        )


@router.api_route(
    "/search/{path:path}",
    methods=["GET", "POST", "PUT", "DELETE", "PATCH"],
)
async def proxy_search(
    path: str,
    request: Request,
    token: TokenPayload = Depends(require_permission("view_transcript")),
):
    settings = get_settings()
    resp = await _proxy_request(
        settings.SEARCH_SERVICE_URL,
        path,
        request,
        token,
    )
    return Response(
        content=resp.content,
        status_code=resp.status_code,
        headers={k: v for k, v in resp.headers.items() if k.lower() not in ("transfer-encoding",)},
    )


@router.api_route(
    "/ingest/{path:path}",
    methods=["GET", "POST", "PUT", "DELETE", "PATCH"],
)
async def proxy_ingest(
    path: str,
    request: Request,
    token: TokenPayload = Depends(require_permission("create_session")),
):
    settings = get_settings()
    resp = await _proxy_request(
        settings.INGEST_SERVICE_URL,
        path,
        request,
        token,
    )
    return Response(
        content=resp.content,
        status_code=resp.status_code,
        headers={k: v for k, v in resp.headers.items() if k.lower() not in ("transfer-encoding",)},
    )
