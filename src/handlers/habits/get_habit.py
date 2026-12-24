from controllers.habit_controller import HabitController
from handlers.base_handler import lambda_handler_with_errors
from utils.response_util import success_response


class GetHabitHandler:
    def __init__(self, event):
        self.controller = HabitController(event)

    def handler(self):
        item = self.controller.get()
        return success_response(body=item.to_dict())


@lambda_handler_with_errors("get_habit")
def lambda_handler(event, context):
    return GetHabitHandler(event).handler()
