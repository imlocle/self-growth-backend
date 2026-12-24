from __future__ import annotations

from functools import lru_cache
from typing import TYPE_CHECKING, Any, Dict

import boto3
from botocore.exceptions import ClientError

from models.errors import ConflictError

if TYPE_CHECKING:
    from mypy_boto3_dynamodb.service_resource import DynamoDBServiceResource, Table
    from mypy_boto3_dynamodb.type_defs import (
        DeleteItemInputTableDeleteItemTypeDef,
        GetItemInputTableGetItemTypeDef,
        PutItemInputTablePutItemTypeDef,
        QueryInputTableQueryTypeDef,
        ScanInputTableScanTypeDef,
        TableAttributeValueTypeDef,
        UpdateItemInputTableUpdateItemTypeDef,
    )


class DynamodbService:
    def __init__(self, table_name: str):
        self.ddb_resource: DynamoDBServiceResource = boto3.resource("dynamodb")
        self.Table: Table = self.ddb_resource.Table(table_name)

    @staticmethod
    def _enhance_request(
        request: Dict[str, Any], default: Dict[str, Any] | None = None
    ) -> Dict[str, Any]:
        default = default or {}
        return {**default, **request}

    def put_new(self, item: dict[str, Any], conflict_message: str) -> None:
        try:
            self.put({"Item": item, "ConditionExpression": "attribute_not_exists(pk)"})
        except ClientError as error:
            if error.response["Error"]["Code"] == "ConditionalCheckFailedException":
                raise ConflictError(conflict_message) from error
            raise

    def put_new_transaction(self, items: list[dict[str, Any]]) -> None:
        try:
            self.ddb_resource.meta.client.transact_write_items(
                TransactItems=[
                    {
                        "Put": {
                            "TableName": self.Table.name,
                            "Item": item,
                            "ConditionExpression": "attribute_not_exists(pk)",
                        }
                    }
                    for item in items
                ],
            )
        except ClientError as error:
            if any(
                reason.get("Code") == "ConditionalCheckFailed"
                for reason in error.response.get("CancellationReasons", [])
            ):
                raise ConflictError("A household record already exists") from error
            raise

    def iter_items(self, fetch_page, request):
        """Yield results across pages, even when a filtered page is empty."""
        while True:
            page = fetch_page(request)
            yield from page["items"]
            cursor = page.get("lastEvaluatedKey")
            if not cursor:
                return
            request = {**request, "ExclusiveStartKey": cursor}

    def get(
        self, request: GetItemInputTableGetItemTypeDef
    ) -> Dict[str, TableAttributeValueTypeDef] | None:
        get_request = self._enhance_request(request, {"ReturnConsumedCapacity": "NONE"})
        response: dict = self.Table.get_item(**get_request)
        return response.get("Item", None)

    def put(
        self, request: PutItemInputTablePutItemTypeDef
    ) -> Dict[str, TableAttributeValueTypeDef] | None:
        response: dict = self.Table.put_item(**request)
        return response.get("ResponseMetadata", None)

    def update(
        self, request: UpdateItemInputTableUpdateItemTypeDef
    ) -> Dict[str, TableAttributeValueTypeDef] | None:
        response: dict = self.Table.update_item(**request)
        return response.get("ResponseMetadata", None)

    def query(self, request: QueryInputTableQueryTypeDef) -> Dict[str, Any]:
        response: dict = self.Table.query(**request)
        return {
            "items": response.get("Items", []),
            "lastEvaluatedKey": response.get("LastEvaluatedKey"),
        }

    def scan(self, request: ScanInputTableScanTypeDef) -> Dict[str, Any]:
        response: dict = self.Table.scan(**request)
        return {
            "items": response.get("Items", []),
            "lastEvaluatedKey": response.get("LastEvaluatedKey"),
        }

    def delete(
        self, request: DeleteItemInputTableDeleteItemTypeDef
    ) -> Dict[str, TableAttributeValueTypeDef]:
        return self.Table.delete_item(**request)


@lru_cache(maxsize=1)
def get_dynamodb_service(table_name: str) -> DynamodbService:
    """Reuse the configured table and SDK client on warm Lambda invocations."""
    return DynamodbService(table_name)
