const express = require("express");
const morgan = require("morgan");
const app = express();
const PORT = 3000;
const PROCESSING_TIME_MS = 1000;

const locks = new Map();

// Request logging
app.use(morgan("dev"));

// Box-Muller transform for normal distribution
function normalRandom(mean, stdDev) {
  const u1 = Math.random();
  const u2 = Math.random();
  const z0 = Math.sqrt(-2.0 * Math.log(u1)) * Math.cos(2.0 * Math.PI * u2);
  return z0 * stdDev + mean;
}

app.get("/lock", async (req, res) => {
  const id = req.query.id;

  if (!id) {
    return res.status(400).json({
      error: "Missing parameter",
      message: "Please provide an id parameter",
    });
  }

  if (locks.has(id)) {
    return res.status(423).json({
      error: "Resource is locked",
      message: `ID ${id} is currently locked. Please try again later.`,
    });
  }

  // Acquire lock for this ID
  locks.set(id, true);

  try {
    // Generate processing time with normal distribution
    // mean = PROCESSING_TIME_MS, standard deviation = PROCESSING_TIME_MS / 6
    // This gives ~99.7% of values within ±3σ (within ±50% of mean)
    const stdDev = PROCESSING_TIME_MS / 6;
    const processingTime = Math.max(
      0,
      normalRandom(PROCESSING_TIME_MS, stdDev)
    );

    await new Promise((resolve) => setTimeout(resolve, processingTime));

    res.json({
      success: true,
      message: `Request for ID ${id} processed successfully`,
    });
  } finally {
    // Release lock
    locks.delete(id);
  }
});

app.listen(PORT, () => {
  console.log(
    `\x1b[32mServer running on \x1b[36mhttp://localhost:${PORT}\x1b[32m\x1b[0m`
  );
  console.log(
    `\x1b[34mTry the endpoint: \x1b[36mhttp://localhost:${PORT}/lock\x1b[34m\x1b[0m`
  );
});
