import { AgentOutput } from "./types";
import { promises as fs } from "fs";

export async function writeJsonReport(filePath: string, result: AgentOutput): Promise<void> {
  const payload = {
    generatedAt: new Date().toISOString(),
    query: result.query,
    status: result.status,
    confidenceScore: result.confidenceScore,
    toolValidation: result.toolValidation,
    securityReview: result.securityReview,
    trace: result.trace,
    llmResponse: result.llmResponse,
  };

  await fs.writeFile(filePath, JSON.stringify(payload, null, 2), "utf8");
}

export function renderTraceSummary(result: AgentOutput) {
  console.log("\n=== Trace Summary ===\n");
  result.trace.forEach((step, index) => {
    console.log(`Step ${index + 1}: ${step.phase}`);
    console.log(`  Status: ${step.status}`);
    console.log(`  Details: ${step.details}`);
    console.log("");
  });
}
