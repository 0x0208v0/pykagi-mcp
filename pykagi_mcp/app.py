from __future__ import annotations

from contextlib import AsyncExitStack
from contextlib import asynccontextmanager
from pathlib import Path

import uvicorn
from fastapi import FastAPI
from fastapi import Request
from fastapi.responses import HTMLResponse
from starlette.templating import Jinja2Templates

from pykagi_mcp import __version__
from pykagi_mcp.mcp_server import mcp

templates = Jinja2Templates(directory=Path(__file__).parent / 'templates')

http_mcp_app = mcp.http_app(path='/mcp', transport='http', stateless_http=True)

streamable_http_mcp_app = mcp.http_app(path='/mcp', transport='streamable-http', stateless_http=True)

sse_mcp_app = mcp.http_app(path='/mcp', transport='sse', stateless_http=True)

mcp_http_apps = (
    http_mcp_app,
    streamable_http_mcp_app,
    sse_mcp_app,
)


@asynccontextmanager
async def combined_lifespan(_: FastAPI):
    """
    Manage all sub-application lifecycles.
    """
    async with AsyncExitStack() as stack:
        try:
            for mounted_app in mcp_http_apps:
                if hasattr(mounted_app, 'router') and hasattr(mounted_app.router, 'lifespan_context'):
                    ctx = mounted_app.router.lifespan_context(mounted_app)
                    await stack.enter_async_context(ctx)
            yield
        except Exception as e:
            print(f'Lifespan error: {e}')


# Create MCP HTTP applications for different transports
http_mcp_app = mcp.http_app(path='/mcp', transport='http', stateless_http=True)
streamable_http_mcp_app = mcp.http_app(path='/mcp', transport='streamable-http', stateless_http=True)
sse_mcp_app = mcp.http_app(path='/mcp', transport='sse', stateless_http=True)

mcp_http_apps = (
    http_mcp_app,
    streamable_http_mcp_app,
    sse_mcp_app,
)

# Create main FastAPI application
app = FastAPI(
    title='pykagi-mcp',
    version=__version__,
    description='MCP server for Kagi search and summarization',
    lifespan=combined_lifespan,
)

# Mount MCP applications on different paths
app.mount('/http', http_mcp_app)
app.mount('/streamable-http', streamable_http_mcp_app)
app.mount('/sse', sse_mcp_app)


@app.get('/health_check')
async def health_check():
    return 'ok'


@app.get('/', response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(request, 'index.html')


if __name__ == '__main__':
    uvicorn.run(
        'pykagi_mcp.app:app',
        host='0.0.0.0',
        port=8867,
        log_level='debug',
        workers=1,
        timeout_graceful_shutdown=0,
    )
