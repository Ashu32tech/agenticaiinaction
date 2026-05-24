import boto3
import logging

# =========================================================
# LOGGER
# =========================================================

logger = logging.getLogger(__name__)

# =========================================================
# BEDROCK CLIENT
# =========================================================

client = boto3.client(
    "bedrock-runtime",
    region_name="us-east-1"
)

# =========================================================
# CONFIG
# =========================================================

GUARDRAIL_ID = "411nbrikpykb"

GUARDRAIL_VERSION = "DRAFT"

# =========================================================
# VALIDATE PROMPT
# =========================================================

def validate_prompt(prompt):

    try:

        logger.info(
            "Applying Bedrock Guardrail"
        )

        response = client.apply_guardrail(

            guardrailIdentifier=GUARDRAIL_ID,

            guardrailVersion=GUARDRAIL_VERSION,

            source="INPUT",

            content=[
                {
                    "text": {
                        "text": prompt
                    }
                }
            ]
        )

        logger.info(
            f"Guardrail response: {response}"
        )

        action = response.get(
            "action",
            "NONE"
        )

        if action == "GUARDRAIL_INTERVENED":

            logger.warning(
                "Guardrail blocked request"
            )

            return "BLOCKED"

        logger.info(
            "Guardrail validation passed"
        )

        return "ALLOWED"

    except Exception as e:

        logger.error(
            f"Guardrail error: {e}"
        )

        raise