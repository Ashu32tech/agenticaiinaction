from bedrock_agentcore import BedrockAgentCoreApp

import boto3
import json
import logging
import traceback
import time

from rag import retrieve_java_context
from guardrails import validate_prompt
from java_policy import enforce_java_only
from observability import trace_request
from memory import save_memory, get_memory
from github_tool import search_github_java_examples

# =========================================================
# LOGGING CONFIG
# =========================================================

logging.basicConfig(
    level=logging.INFO,
    format=(
        "%(asctime)s | "
        "%(levelname)s | "
        "%(message)s"
    )
)

logger = logging.getLogger(__name__)

# =========================================================
# AGENTCORE APP
# =========================================================

logger.info("Starting Bedrock AgentCore App")

app = BedrockAgentCoreApp()

# =========================================================
# CONFIG
# =========================================================

REGION = "us-east-1"

MODEL_ID = "amazon.nova-lite-v1:0"

logger.info(f"Using model: {MODEL_ID}")

# =========================================================
# BEDROCK RUNTIME CLIENT
# =========================================================

try:

    bedrock_runtime = boto3.client(
        "bedrock-runtime",
        region_name=REGION
    )

    logger.info(
        "Bedrock runtime client initialized"
    )

except Exception as e:

    logger.error(
        f"Failed to initialize Bedrock client: {e}"
    )

    raise

# =========================================================
# ENTRYPOINT
# =========================================================

@app.entrypoint
async def java_coding_agent(payload):

    start_time = time.time()

    logger.info(
        "================================================="
    )

    logger.info("New request received")

    try:

        logger.info(f"Payload: {payload}")

        # =================================================
        # INPUT
        # =================================================

        user_prompt = payload.get("prompt", "")

        session_id = payload.get(
            "session_id",
            "default"
        )

        logger.info(
            f"Session ID: {session_id}"
        )

        logger.info(
            f"Prompt: {user_prompt}"
        )

        # =================================================
        # GUARDRAILS VALIDATION
        # =================================================

        logger.info(
            "Running guardrails validation"
        )

        action = validate_prompt(user_prompt)

        logger.info(
            f"Guardrails result: {action}"
        )

        if action == "BLOCKED":

            logger.warning(
                "Request blocked by guardrails"
            )

            return {
                "status": "BLOCKED",
                "error": "Blocked by Guardrails"
            }

        # =================================================
        # JAVA POLICY
        # =================================================

        logger.info(
            "Validating Java-only policy"
        )

        if not enforce_java_only(user_prompt):

            logger.warning(
                "Non-Java request detected"
            )

            return {
                "status": "DENIED",
                "error": (
                    "Only Java coding requests "
                    "are allowed"
                )
            }

        logger.info(
            "Java policy validation passed"
        )

        # =================================================
        # MEMORY
        # =================================================

        logger.info(
            "Fetching Redis memory"
        )

        memory_context = get_memory(session_id)

        logger.info(
            "Memory retrieval successful"
        )

        # =================================================
        # RAG
        # =================================================

        logger.info(
            "Starting RAG retrieval"
        )

        rag_context = retrieve_java_context(
            user_prompt
        )

        logger.info(
            "RAG retrieval successful"
        )

        # =================================================
        # GITHUB SEARCH
        # =================================================

        logger.info(
            "Searching GitHub examples"
        )

        github_examples = (
            search_github_java_examples(
                user_prompt
            )
        )

        logger.info(
            "GitHub search successful"
        )

        # =================================================
        # SYSTEM PROMPT
        # =================================================

        logger.info(
            "Building system prompt"
        )

        system_prompt = f"""
You are an enterprise Java coding assistant.

STRICT RULES:
- Generate ONLY Java code
- Never generate Python, JavaScript, Go, or C++
- Use latest Java 21 features when applicable
- Use enterprise coding standards
- Use secure coding practices
- Prefer modern Java APIs
- Add comments in generated code

Memory Context:
{memory_context}

Java RAG Context:
{rag_context}

GitHub Examples:
{github_examples}
"""

        # =================================================
        # NOVA PAYLOAD
        # =================================================

        logger.info(
            "Preparing Bedrock payload"
        )

        body = {

            "schemaVersion": "messages-v1",

            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "text": (
                                f"{system_prompt}\n\n"
                                f"User Request:\n"
                                f"{user_prompt}"
                            )
                        }
                    ]
                }
            ],

            "inferenceConfig": {
                "max_new_tokens": 2000,
                "temperature": 0.2,
                "top_p": 0.9
            }
        }

        logger.info(
            "Invoking Bedrock model"
        )

        # =================================================
        # MODEL INVOCATION
        # =================================================

        response = bedrock_runtime.invoke_model(

            modelId=MODEL_ID,

            body=json.dumps(body),

            contentType="application/json",

            accept="application/json"
        )

        logger.info(
            "Bedrock invocation successful"
        )

        response_body = json.loads(
            response["body"].read()
        )

        logger.info(
            f"Raw Bedrock response: "
            f"{json.dumps(response_body)[:1000]}"
        )

        # =================================================
        # RESPONSE PARSING
        # =================================================

        logger.info(
            "Parsing model response"
        )

        final_response = (
            response_body["output"]
            ["message"]
            ["content"][0]
            ["text"]
        )

        logger.info(
            "Response parsing successful"
        )

        # =================================================
        # MEMORY SAVE
        # =================================================

        logger.info(
            "Saving memory to Redis"
        )

        save_memory(
            session_id,
            user_prompt,
            final_response
        )

        logger.info(
            "Memory saved successfully"
        )

        # =================================================
        # OBSERVABILITY
        # =================================================

        logger.info(
            "Sending traces to Langfuse"
        )

        trace_request(
            user_prompt,
            final_response
        )

        logger.info(
            "Tracing completed"
        )

        total_time = (
            time.time() - start_time
        )

        logger.info(
            f"Request completed in "
            f"{total_time:.2f} seconds"
        )

        logger.info(
            "================================================="
        )

        return {
            "status": "SUCCESS",
            "response": final_response
        }

    except Exception as e:

        logger.error(
            "APPLICATION ERROR OCCURRED"
        )

        logger.error(str(e))

        logger.error(
            traceback.format_exc()
        )

        return {
            "status": "ERROR",
            "error": str(e)
        }

# =========================================================
# MAIN
# =========================================================
if __name__ == "__main__":

    import asyncio

    logger.info("Starting Java Agent")

    while True:

        print("\n===================================")
        print("JAVA AGENT INPUT")
        print("===================================")

        user_input = input(
            "\nEnter Java Prompt (or exit): "
        )

        if user_input.lower() == "exit":

            print("Exiting application...")

            break

        payload = {

            "prompt": user_input,

            "session_id": "local-user"
        }

        result = asyncio.run(
            java_coding_agent(payload)
        )

        print("\n===================================")
        print("AGENT RESPONSE")
        print("===================================\n")

        print(
            json.dumps(
                result,
                indent=2
            )
        )