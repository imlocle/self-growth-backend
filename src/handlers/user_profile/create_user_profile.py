from controllers.user_profile_controller import UserProfileController
from handlers.base_handler import lambda_handler_with_errors
from utils.response_util import success_response


class CreateUserProfileHandler:
    def __init__(self, event):
        self.controller = UserProfileController(event)

    def handler(self):
        profile = self.controller.create()
        return success_response(body=profile.to_dict(), status_code=201)


@lambda_handler_with_errors("create_user_profile")
def lambda_handler(event, context):
    return CreateUserProfileHandler(event).handler()
