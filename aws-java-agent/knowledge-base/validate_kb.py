from opensearchpy import OpenSearch, RequestsHttpConnection
from requests_aws4auth import AWS4Auth

import boto3
import json
import sys

# =========================================================
# CONFIG
# =========================================================

HOST = "rj6ecydlc1nf64wt33oj.us-east-1.aoss.amazonaws.com"

REGION = "us-east-1"

KB_ID = "SLODZVFXKA"

INDEX_NAME = "java-index"

# ACTIVE MODEL
MODEL_ARN = (
    "arn:aws:bedrock:us-east-1::foundation-model/"
    "amazon.nova-lite-v1:0"
)

# =========================================================
# AWS SESSION
# =========================================================

try:

    session = boto3.Session(profile_name="default")

    credentials = session.get_credentials()

    current_credentials = credentials.get_frozen_credentials()

except Exception as e:

    print(f"AWS credential error: {e}")

    sys.exit(1)

# =========================================================
# AWS AUTH
# =========================================================

awsauth = AWS4Auth(
    current_credentials.access_key,
    current_credentials.secret_key,
    REGION,
    "aoss",
    session_token=current_credentials.token
)

# =========================================================
# OPENSEARCH CLIENT
# =========================================================

client = OpenSearch(
    hosts=[{
        "host": HOST,
        "port": 443
    }],
    http_auth=awsauth,
    use_ssl=True,
    verify_certs=True,
    connection_class=RequestsHttpConnection
)

# =========================================================
# VALIDATE OPENSEARCH INDEX
# =========================================================

print("\n========================================")
print("1. VALIDATING OPENSEARCH INDEX")
print("========================================")

try:

    indices = client.cat.indices(format="json")

    print(json.dumps(indices, indent=2))

except Exception as e:

    print(f"Failed to list indices: {e}")

    sys.exit(1)

# =========================================================
# VALIDATE INDEX MAPPING
# =========================================================

print("\n========================================")
print("2. VALIDATING INDEX MAPPING")
print("========================================")

try:

    mapping = client.indices.get(index=INDEX_NAME)

    print(json.dumps(mapping, indent=2))

    vector_config = (
        mapping[INDEX_NAME]
        ["mappings"]
        ["properties"]
        ["vector"]
    )

    print("\nVector Configuration:")

    print(json.dumps(vector_config, indent=2))

    engine = (
        vector_config
        ["method"]
        ["engine"]
    )

    if engine.lower() == "faiss":

        print("\nFAISS engine validation SUCCESS")

    else:

        print("\nFAISS engine validation FAILED")

except Exception as e:

    print(f"Index validation failed: {e}")

    sys.exit(1)

# =========================================================
# VALIDATE KNOWLEDGE BASE
# =========================================================

print("\n========================================")
print("3. VALIDATING KNOWLEDGE BASE")
print("========================================")

try:

    bedrock_agent = boto3.client(
        "bedrock-agent",
        region_name=REGION
    )

    kb_response = bedrock_agent.get_knowledge_base(
        knowledgeBaseId=KB_ID
    )

    print(json.dumps(kb_response, indent=2, default=str))

    kb_status = (
        kb_response["knowledgeBase"]["status"]
    )

    print(f"\nKnowledge Base Status: {kb_status}")

except Exception as e:

    print(f"Knowledge Base validation failed: {e}")

    sys.exit(1)

# =========================================================
# VALIDATE RAG RETRIEVAL
# =========================================================

print("\n========================================")
print("4. VALIDATING RAG RETRIEVAL")
print("========================================")

try:

    runtime_client = boto3.client(
        "bedrock-agent-runtime",
        region_name=REGION
    )

    response = runtime_client.retrieve_and_generate(
        input={
            "text": (
                "Explain Java 21 Sequenced Collections "
                "with examples"
            )
        },
        retrieveAndGenerateConfiguration={
            "type": "KNOWLEDGE_BASE",
            "knowledgeBaseConfiguration": {
                "knowledgeBaseId": KB_ID,
                "modelArn": MODEL_ARN
            }
        }
    )

    print("\nRAG RESPONSE:\n")

    print(
        response["output"]["text"]
    )

except Exception as e:

    print(f"RAG retrieval failed: {e}")

    sys.exit(1)

# =========================================================
# SUCCESS
# =========================================================

print("\n========================================")
print("VALIDATION SUCCESSFUL")
print("========================================")