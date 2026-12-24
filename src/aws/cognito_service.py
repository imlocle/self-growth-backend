from __future__ import annotations

import os
from functools import lru_cache
from typing import TYPE_CHECKING, Any, Dict

import boto3

from models.errors import AuthenticationError

if TYPE_CHECKING:
    from mypy_boto3_cognito_idp.client import CognitoIdentityProviderClient
    from mypy_boto3_cognito_idp.type_defs import (
        GetUserRequestTypeDef,
        InitiateAuthRequestTypeDef,
        SignUpRequestTypeDef,
    )


class CognitoService:
    def __init__(self):
        self.client_id = os.getenv("COGNITO_CLIENT_ID")
        if not self.client_id:
            raise RuntimeError("COGNITO_CLIENT_ID env var is not set")
        self.client = get_cognito_client()

    def initiate_auth(self, username: str, password: str) -> Dict[str, Any]:
        params: InitiateAuthRequestTypeDef = {
            "AuthFlow": "USER_PASSWORD_AUTH",
            "AuthParameters": {"USERNAME": username, "PASSWORD": password},
            "ClientId": self.client_id,
        }
        response = self.client.initiate_auth(**params)

        auth_result = response.get("AuthenticationResult", {})
        if not auth_result.get("AccessToken"):
            raise AuthenticationError("Authentication failed")

        return {
            "access_token": auth_result.get("AccessToken"),
            "id_token": auth_result.get("IdToken"),
            "refresh_token": auth_result.get("RefreshToken"),
            "expires_in": auth_result.get("ExpiresIn"),
            "expires_tn": auth_result.get("ExpiresIn"),
            "token_type": auth_result.get("TokenType"),
        }

    def sign_up(
        self,
        email: str,
        password: str,
        phone_number: str | None = None,
        first_name: str | None = None,
        last_name: str | None = None,
    ) -> Dict[str, Any]:
        user_attributes = [
            {"Name": "email", "Value": email},
        ]
        if phone_number:
            user_attributes.append({"Name": "phone_number", "Value": phone_number})
        if first_name:
            user_attributes.append({"Name": "given_name", "Value": first_name})
        if last_name:
            user_attributes.append({"Name": "family_name", "Value": last_name})

        params: SignUpRequestTypeDef = {
            "ClientId": self.client_id,
            "Username": email,
            "Password": password,
            "UserAttributes": user_attributes,
        }
        resp = self.client.sign_up(**params)

        return {
            "user_sub": resp.get("UserSub"),
            "user_confirmed": resp.get("UserConfirmed", False),
            "code_delivery": resp.get("CodeDeliveryDetails", {}),
            "message": "Signup successful. Please confirm the code sent to your email.",
        }

    def confirm_sign_up(self, email: str, confirmation_code: str) -> Dict[str, Any]:
        """
        Confirm a Cognito user's signup using the emailed confirmation code.
        Public operation; no JWT required.
        """
        self.client.confirm_sign_up(
            ClientId=self.client_id,
            Username=email,
            ConfirmationCode=confirmation_code,
        )
        return {
            "message": "Signup confirmed. You can now log in.",
        }

    def get_user(self, access_token: str) -> Dict[str, Any]:
        """
        Fetch user attributes from Cognito using an access token.
        """
        params: GetUserRequestTypeDef = {"AccessToken": access_token}
        resp = self.client.get_user(**params)

        return resp

    def refresh_auth(self, refresh_token: str) -> Dict[str, Any]:
        """
        Refresh authentication tokens using a refresh token.
        """
        params: InitiateAuthRequestTypeDef = {
            "AuthFlow": "REFRESH_TOKEN_AUTH",
            "AuthParameters": {"REFRESH_TOKEN": refresh_token},
            "ClientId": self.client_id,
        }
        response = self.client.initiate_auth(**params)

        auth_result = response.get("AuthenticationResult", {})
        if not auth_result.get("AccessToken"):
            raise AuthenticationError("Token refresh failed")

        return {
            "access_token": auth_result.get("AccessToken"),
            "id_token": auth_result.get("IdToken"),
            "expires_in": auth_result.get("ExpiresIn"),
            "token_type": auth_result.get("TokenType"),
        }


@lru_cache(maxsize=1)
def get_cognito_client() -> CognitoIdentityProviderClient:
    return boto3.client("cognito-idp")
