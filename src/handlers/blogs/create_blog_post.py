from controllers.blog_post_controller import BlogPostController
from handlers.base_handler import lambda_handler_with_errors
from utils.response_util import success_response


class CreateBlogPostHandler:
    def __init__(self, event):
        self.controller = BlogPostController(event)

    def handler(self):
        item = self.controller.create()
        return success_response(body=item.to_dict(), status_code=201)


@lambda_handler_with_errors("create_blog_post")
def lambda_handler(event, context):
    return CreateBlogPostHandler(event).handler()
