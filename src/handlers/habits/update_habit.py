from controllers.habit_controller import HabitController
from handlers.base_handler import lambda_handler_with_errors
from utils.response_util import success_response


class UpdateHabitHandler:
    def __init__(self, event):
        self.controller = HabitController(event)

    def handler(self):
        item = self.controller.update()
        return success_response(body=item.to_dict())


@lambda_handler_with_errors("update_habit")
def lambda_handler(event, context):
    return UpdateHabitHandler(event).handler()
