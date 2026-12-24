from controllers.habit_controller import HabitController
from handlers.base_handler import lambda_handler_with_errors
from utils.response_util import success_response


class CreateHabitHandler:
    def __init__(self, event):
        self.controller = HabitController(event)

    def handler(self):
        item = self.controller.create()
        return success_response(body=item.to_dict(), status_code=201)


@lambda_handler_with_errors("create_habit")
def lambda_handler(event, context):
    return CreateHabitHandler(event).handler()
