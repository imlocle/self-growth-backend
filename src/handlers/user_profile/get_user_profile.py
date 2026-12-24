from controllers.user_profile_controller import UserProfileController
from handlers.base_handler import lambda_handler_with_errors
from utils.response_util import success_response


class GetUserProfileHandler:
    def __init__(self, event):
        self.controller = UserProfileController(event)

    def handler(self):
        profile = self.controller.get()
        return success_response(body=profile.to_dict(), status_code=200)


@lambda_handler_with_errors("get_user_profile")
def lambda_handler(event, context):
    return GetUserProfileHandler(event).handler()
