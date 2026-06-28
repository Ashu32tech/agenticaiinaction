import express from "express";
import { runAgentWorkflow } from "./agent";

const app = express();
const port = process.env.PORT ? Number(process.env.PORT) : 3000;

app.use(express.json());

app.get("/", (req, res) => {
  res.send(`<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Enterprise Agent Validation</title>
  <style>
    body { font-family: Arial, sans-serif; margin: 24px; background: #f7f9fc; color: #111; }
    h1 { color: #1f4e79; }
    textarea { width: 100%; max-width: 800px; font-size: 14px; padding: 10px; border: 1px solid #ccc; border-radius: 6px; }
    button { margin-top: 10px; padding: 10px 18px; font-size: 14px; }
    pre { background: #fff; padding: 16px; border: 1px solid #d9e2ec; border-radius: 8px; white-space: pre-wrap; }
    .section { margin-top: 24px; }
  </style>
</head>
<body>
  <h1>Enterprise Agent Validation Dashboard</h1>
  <p>Enter a query and run the validation pipeline in the browser.</p>

  <div class="section">
    <form id="run-form">
      <label for="query">Agent query:</label><br />
      <textarea id="query" rows="5">Audit the enterprise agent workflow for compliance and security.</textarea><br />
      <button type="submit">Run validation</button>
    </form>
  </div>

  <div id="output" class="section"></div>

  <script>
    const form = document.getElementById("run-form");
    const output = document.getElementById("output");

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      output.innerHTML = "<p>Running validation...</p>";

      const query = document.getElementById("query").value;
      const response = await fetch("/api/run", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query }),
      });

      if (!response.ok) {
        output.innerHTML = '<p style="color:red;">Request failed: ' + response.statusText + '</p>';
        return;
      }

      const result = await response.json();
      output.innerHTML = '<h2>Validation Result</h2><pre>' + JSON.stringify(result, null, 2) + '</pre>';
    });
  </script>
</body>
</html>`);
});

app.post("/api/run", async (req, res) => {
  const query = typeof req.body?.query === "string" && req.body.query.trim().length > 0
    ? req.body.query.trim()
    : "Generate a secure summary of the latest enterprise guideline for customer data handling.";

  try {
    const result = await runAgentWorkflow(query);
    res.json(result);
  } catch (error) {
    res.status(500).json({ error: "Failed to run agent workflow.", details: String(error) });
  }
});

app.listen(port, () => {
  console.log(`Enterprise Agent Validation web server running at http://localhost:${port}`);
});
