import logging

from slack_bolt.adapter.starlette.async_handler import AsyncSlackRequestHandler
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.responses import RedirectResponse
from starlette.responses import Response
from starlette.routing import Route

from app.config import config
from app.env import env

logger = logging.getLogger(__name__)

req_handler = AsyncSlackRequestHandler(env.app)


async def endpoint(req: Request):
    return await req_handler.handle(req)


async def health(req: Request):
    try:
        await env.slack_client.api_test()
        slack_healthy = True
    except Exception:
        slack_healthy = False

    return JSONResponse(
        {
            "healthy": slack_healthy,
            "slack": slack_healthy,
        }
    )


async def get_file(request: Request):
    from app.utils.s3 import download_file

    object_name = request.path_params.get("object_name")
    print(f"object_name: {object_name}")
    if not object_name:
        return JSONResponse({"error": "Object name is required"}, status_code=400)
    file_data = download_file(object_name)

    if file_data is None:
        return JSONResponse({"error": "File not found"}, status_code=404)

    return Response(content=file_data)


async def root(req: Request):
    return RedirectResponse(url="https://github.com/transcental/cdn")


app = Starlette(
    debug=True if config.environment != "production" else False,
    routes=[
        Route(path="/", endpoint=root, methods=["GET"]),
        Route(path="/slack/events", endpoint=endpoint, methods=["POST"]),
        Route(path="/health", endpoint=health, methods=["GET"]),
        Route(path="/cdn/{object_name}", endpoint=get_file, methods=["GET"]),
    ],
    lifespan=env.enter,
)
