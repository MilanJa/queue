# FastAPI Proxy Server

A FastAPI server that proxies requests to the Express lock server with automatic retry logic.

## Setup

1. Create a virtual environment:

   ```bash
   python -m venv venv
   ```

2. Activate the virtual environment:

   - Windows: `venv\Scripts\activate`
   - Linux/Mac: `source venv/bin/activate`

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Run the server:
   ```bash
   uvicorn main:app --reload
   ```

The server will start on `http://localhost:8000`

## Usage

Make requests to `/request/{id}` where `{id}` is the lock ID you want to request.

Example:

```bash
curl http://localhost:8000/request/1
```

This endpoint will:

- Call the Express server's `/lock?id={id}` endpoint
- If the resource is locked (423 status), automatically retry every 100ms
- Return the successful response once the lock is available
- Timeout after 100 retries with a 504 error

## Configuration

You can adjust the retry behavior in `main.py`:

- `MAX_RETRIES`: Maximum number of retry attempts (default: 100)
- `RETRY_DELAY_MS`: Delay between retries in milliseconds (default: 100)
- `EXPRESS_SERVER_URL`: URL of the Express server (default: http://localhost:3000)
