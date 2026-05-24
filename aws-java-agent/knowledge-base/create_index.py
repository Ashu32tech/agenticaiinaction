from opensearchpy import OpenSearch, RequestsHttpConnection
from requests_aws4auth import AWS4Auth

import boto3
import json

host = "rj6ecydlc1nf64wt33oj.us-east-1.aoss.amazonaws.com"
region = "us-east-1"
service = "aoss"

credentials = boto3.Session().get_credentials()

awsauth = AWS4Auth(
    credentials.access_key,
    credentials.secret_key,
    region,
    service,
    session_token=credentials.token
)

client = OpenSearch(
    hosts=[{
        'host': host,
        'port': 443
    }],
    http_auth=awsauth,
    use_ssl=True,
    verify_certs=True,
    connection_class=RequestsHttpConnection
)

index_body = {
    "settings": {
        "index": {
            "knn": True
        }
    },
    "mappings": {
        "properties": {
            "vector": {
                "type": "knn_vector",
                "dimension": 1024
            },
            "text": {
                "type": "text"
            },
            "metadata": {
                "type": "text"
            }
        }
    }
}

response = client.indices.create(
    index="java-index",
    body=index_body
)

print(json.dumps(response, indent=2))