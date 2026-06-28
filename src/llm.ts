import dotenv from "dotenv";
import OpenAI from "openai";

dotenv.config({ override: true });

// Call the OpenAI Responses API; allow an optional model override.
export async function callLLM(prompt: string, modelOverride?: string): Promise<string> {
  if (!process.env.OPENAI_API_KEY) {
    throw new Error("OPENAI_API_KEY must be set to call the real model.");
  }

  const client = new OpenAI({ apiKey: process.env.OPENAI_API_KEY });
  const model = modelOverride ?? process.env.OPENAI_MODEL ?? "gpt-4.1-mini";
  const response = await client.responses.create({
    model,
    input: prompt,
  });

  const output = ((response.output?.[0] as any)?.content?.[0] as any)?.text;
  if (typeof output === "string") {
    return output;
  }

  if (Array.isArray(response.output)) {
    return response.output
      .map((item: any) => {
        if (typeof item === "string") return item;
        if (item && typeof item === "object" && Array.isArray(item.content)) {
          return item.content
            .map((chunk: any) => (typeof chunk === "string" ? chunk : ""))
            .join("");
        }
        return "";
      })
      .join("");
  }

  return "";
}
