from typing import Any

from botocore.exceptions import ClientError

from aws.cognito_service import CognitoService
from models.auth import AuthUser
from models.errors import (
    AuthenticationError,
    CognitoError,
    EmailConflictError,
    InvalidConfirmationCodeError,
    InvalidCredentialsError,
    UserNotConfirmedError,
    ValidationError,
)


class AuthService:
    def __init__(self, cognito_service: CognitoService | None = None):
        self.cognito_service = cognito_service or CognitoService()

    def login(self, username: str, password: str) -> dict[str, Any]:
        try:
            return self.cognito_service.initiate_auth(
                username=username, password=password
            )
        except ClientError as error:
            code = error.response["Error"]["Code"]
            if code in {"NotAuthorizedException", "UserNotFoundException"}:
                raise InvalidCredentialsError() from error
            if code == "UserNotConfirmedException":
                raise UserNotConfirmedError() from error
            raise CognitoError("Login failed", "initiate_auth") from error

    def signup(
        self,
        email: str,
        password: str,
        phone_number: str | None = None,
        first_name: str | None = None,
        last_name: str | None = None,
    ) -> dict[str, Any]:
        try:
            return self.cognito_service.sign_up(
                email=email,
                password=password,
                phone_number=phone_number,
                first_name=first_name,
                last_name=last_name,
            )
        except ClientError as error:
            code = error.response["Error"]["Code"]
            if code == "UsernameExistsException":
                raise EmailConflictError() from error
            if code == "InvalidPasswordException":
                raise ValidationError(
                    "Password does not meet Cognito policy", field="password"
                ) from error
            if code == "InvalidParameterException":
                raise ValidationError("Invalid signup parameters") from error
            raise CognitoError("Signup failed", "sign_up") from error

    def confirm_signup(self, email: str, confirmation_code: str) -> dict[str, Any]:
        try:
            return self.cognito_service.confirm_sign_up(email, confirmation_code)
        except ClientError as error:
            code = error.response["Error"]["Code"]
            if code in {
                "CodeMismatchException",
                "ExpiredCodeException",
                "UserNotFoundException",
            }:
                raise InvalidConfirmationCodeError() from error
            if code == "NotAuthorizedException":
                raise ValidationError("Account cannot be confirmed") from error
            raise CognitoError("Confirmation failed", "confirm_sign_up") from error

    def get_user_from_cognito(self, access_token: str) -> AuthUser:
        try:
            response = self.cognito_service.get_user(access_token=access_token)
            return AuthUser.from_cognito(response)
        except ClientError as error:
            if error.response["Error"]["Code"] == "NotAuthorizedException":
                raise AuthenticationError("Invalid or expired access token") from error
            raise CognitoError("Could not fetch user", "get_user") from error

    def refresh_token(self, refresh_token: str) -> dict[str, Any]:
        try:
            return self.cognito_service.refresh_auth(refresh_token=refresh_token)
        except ClientError as error:
            if error.response["Error"]["Code"] in {
                "NotAuthorizedException",
                "UserNotFoundException",
            }:
                raise AuthenticationError("Invalid or expired refresh token") from error
            raise CognitoError("Could not refresh token", "refresh_auth") from error
