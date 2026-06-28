import { runAgentWorkflow } from "./agent";
import { renderDashboard } from "./dashboard";
import { writeJsonReport } from "./report";

function parseArgs(args: string[]) {
  const parsed = {
    queryParts: [] as string[],
    exportPath: "",
  };

  for (let i = 0; i < args.length; i++) {
    if (args[i] === "--export" || args[i] === "-o") {
      parsed.exportPath = args[i + 1] ?? "report.json";
      i++;
      continue;
    }
    parsed.queryParts.push(args[i]);
  }

  return parsed;
}

async function main() {
  const defaultQuery = "Generate a secure summary of the latest enterprise guideline for customer data handling.";
  const { queryParts, exportPath } = parseArgs(process.argv.slice(2));
  const userQuery = queryParts.length > 0 ? queryParts.join(" ") : defaultQuery;

  console.log("\n=== Enterprise Agent Validation CLI ===\n");
  const result = await runAgentWorkflow(userQuery);
  renderDashboard(result);

  if (exportPath) {
    await writeJsonReport(exportPath, result);
    console.log(`\nExported JSON report to ${exportPath}`);
  }

  if (result.status === "FAIL") {
    process.exit(1);
  }
}

main().catch((error) => {
  console.error("Agent workflow failed:", error);
  process.exit(1);
});
