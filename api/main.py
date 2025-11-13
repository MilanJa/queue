"""
FastAPI Proxy Server for Express Lock Endpoint

This server acts as a proxy to an Express server that implements ID-based resource locking.
When the Express server returns a 423 (Locked) status, this server automatically retries
the request until the lock is released, providing a seamless queueing experience.

Configuration:
    EXPRESS_SERVER_URL: URL of the Express server to proxy requests to
    MAX_RETRIES: Maximum number of retry attempts before timing out
    RETRY_DELAY_MS: Delay in milliseconds between retry attempts
"""

import asyncio

import httpx
from fastapi import FastAPI, HTTPException

app = FastAPI(
    title="Queue Proxy Server",
    description="Proxies requests to Express server with automatic retry logic for locked resources",
    version="1.0.0",
)

EXPRESS_SERVER_URL = "http://localhost:3000"
MAX_RETRIES = 100
RETRY_DELAY_MS = 50  # milliseconds


@app.get("/request/{id}")
async def request_with_lock(id: int):
    """
    Request a locked resource by ID with automatic retry logic.

    This endpoint proxies requests to the Express server and automatically retries
    when the resource is locked (423 status code). It will continue retrying until
    either the request succeeds or the maximum number of retries is exceeded.

    Args:
        id (int): The unique identifier of the resource to request

    Returns:
        dict: The successful response from the Express server

    Raises:
        HTTPException:
            - 423: If the resource is locked (returned by Express)
            - 400: If the ID parameter is invalid (returned by Express)
            - 503: If unable to connect to the Express server
            - 504: If maximum retries exceeded while waiting for lock

    Example:
        GET /request/42

        Success response:
        {
            "success": true,
            "message": "Request for ID 42 processed successfully"
        }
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
    """
    Root endpoint providing API information.

    Returns:
        dict: Welcome message and usage information
    """
    return {
        "message": "FastAPI proxy server for Express lock endpoint",
        "usage": "GET /request/{id} - Make a request that waits for lock availability",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
