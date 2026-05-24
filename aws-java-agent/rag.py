import boto3
import json

# =========================================================
# CONFIG
# =========================================================

REGION = "us-east-1"

KNOWLEDGE_BASE_ID = "SLODZVFXKA"

# ACTIVE MODEL
MODEL_ARN = (
    "arn:aws:bedrock:us-east-1::foundation-model/"
    "amazon.nova-lite-v1:0"
)

# =========================================================
# BEDROCK RUNTIME CLIENT
# =========================================================

kb_client = boto3.client(
    "bedrock-agent-runtime",
    region_name=REGION
)

# =========================================================
# RAG RETRIEVAL FUNCTION
# =========================================================

def retrieve_java_context(query: str):

    try:

        response = kb_client.retrieve_and_generate(

            input={
                "text": query
            },

            retrieveAndGenerateConfiguration={

                "type": "KNOWLEDGE_BASE",

                "knowledgeBaseConfiguration": {

                    "knowledgeBaseId": KNOWLEDGE_BASE_ID,

                    "modelArn": MODEL_ARN
                }
            }
        )

        return response["output"]["text"]

    except Exception as e:

        return f"RAG retrieval failed: {str(e)}"
