import asyncio

import httpx
from fastapi import FastAPI, HTTPException

app = FastAPI()

EXPRESS_SERVER_URL = "http://localhost:3000"
MAX_RETRIES = 100
RETRY_DELAY_MS = 50  # milliseconds


@app.get("/request/{id}")
async def request_with_lock(id: int):
    """
    Make a request to the Express server with the given ID.
    This endpoint will retry if the resource is locked (423 status),
    waiting until the lock is released and a successful response is received.
    """
    url = f"{EXPRESS_SERVER_URL}/lock?id={id}"

    async with httpx.AsyncClient(timeout=30.0) as client:
        for attempt in range(MAX_RETRIES):
            try:
                response = await client.get(url)

                if response.status_code == 200:
                    # Success! Return the response
                    return response.json()

                elif response.status_code == 423:
                    # Resource is locked, wait and retry
                    await asyncio.sleep(RETRY_DELAY_MS / 1000)
                    continue

                else:
                    # Other error status codes
                    raise HTTPException(
                        status_code=response.status_code,
                        detail=f"Express server returned status {response.status_code}: {response.text}",
                    )

            except httpx.RequestError as e:
                raise HTTPException(
                    status_code=503,
                    detail=f"Failed to connect to Express server: {str(e)}",
                )

        # Max retries exceeded
        raise HTTPException(
            status_code=504,
            detail=f"Max retries ({MAX_RETRIES}) exceeded while waiting for lock on ID {id}",
        )


@app.get("/")
async def root():
    return {
        "message": "FastAPI proxy server for Express lock endpoint",
        "usage": "GET /request/{id} - Make a request that waits for lock availability",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
