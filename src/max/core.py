from maxapi import Bot, Dispatcher

from src.max.contexts import Context


bot = Bot(
    auto_requests=False,
    after_input_media_delay=1.0,
)

dp = Dispatcher(
    storage=Context,
)
