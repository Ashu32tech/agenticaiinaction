from opensearchpy import OpenSearch, RequestsHttpConnection
from requests_aws4auth import AWS4Auth

import boto3

host = "rj6ecydlc1nf64wt33oj.us-east-1.aoss.amazonaws.com"

region = "us-east-1"
service = "aoss"

session = boto3.Session(profile_name="default")

credentials = session.get_credentials()

current_credentials = credentials.get_frozen_credentials()

awsauth = AWS4Auth(
    current_credentials.access_key,
    current_credentials.secret_key,
    region,
    service,
    session_token=current_credentials.token
)

client = OpenSearch(
    hosts=[{
        "host": host,
        "port": 443
    }],
    http_auth=awsauth,
    use_ssl=True,
    verify_certs=True,
    connection_class=RequestsHttpConnection
)

response = client.indices.delete(index="java-index")

print(response)