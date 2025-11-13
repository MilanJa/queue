# Queue Server

An Express server with a single endpoint that implements a locking mechanism.

## Setup

1. Install dependencies:

   ```
   npm install
   ```

2. Start the server:
   ```
   npm start
   ```

## Usage

The server exposes a single endpoint at `http://localhost:3000/lock`

- **First request**: Acquires the lock and processes for 3 seconds, then returns success
- **Subsequent/parallel requests**: Return HTTP 423 (Locked) status while the lock is held

## Testing

You can test the locking behavior by making parallel requests:

```bash
# Terminal 1
curl http://localhost:3000/lock

# Terminal 2 (immediately after)
curl http://localhost:3000/lock
```

The second request will fail with a 423 status code while the first is processing.
