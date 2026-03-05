from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.routers import exchange, health


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    # Shutdown: close the httpx client if it was created
    if exchange._client is not None:
        await exchange._client.close()


app = FastAPI(
    title="Cloud API — Exchange Rates",
    description="Exchange rate proxy for international students (ECB data via Frankfurter)",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(health.router)
app.include_router(exchange.router)
