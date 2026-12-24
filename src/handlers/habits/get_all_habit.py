from controllers.habit_controller import HabitController
from handlers.base_handler import lambda_handler_with_errors
from utils.response_util import success_response


class GetAllHabitHandler:
    def __init__(self, event):
        self.controller = HabitController(event)

    def handler(self):
        return success_response(body=self.controller.get_all())


@lambda_handler_with_errors("get_all_habit")
def lambda_handler(event, context):
    return GetAllHabitHandler(event).handler()
