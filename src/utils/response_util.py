import json

from utils.helper import dict_keys_to_camel_case

CORS_HEADERS = {
    "Content-Type": "application/json",
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET,POST,PUT,DELETE,OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type,X-Amz-Date,Authorization,X-Api-Key",
}


def get_headers() -> dict[str, str]:
    return {**CORS_HEADERS}


def success_response(body: dict, status_code: int = 200):
    camel_case_body = dict_keys_to_camel_case(body)
    return {
        "statusCode": status_code,
        "headers": get_headers(),
        "body": "" if status_code == 204 else json.dumps(camel_case_body),
    }
