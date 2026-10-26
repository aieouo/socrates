from asyncio import CancelledError, create_task, sleep

from src.constants.texts import StatusText
from src.max.bot import bot
from src.max.contexts import Context
from src.settings import logger


async def clear(context: Context, is_expired: bool = False) -> None:
    logger.info("%s | %s | clear", context.user, context.stage)

    if context.notice_id:
        await bot.edit_message(context.notice_id, context.exit_notice)

    if not is_expired and context.task:
        context.task.cancel()

    await context.clear()


async def stop(context: Context, is_expired: bool = False) -> None:
    if context.message_id:
        await bot.edit_message(context.message_id, StatusText.STOPPED, [])

    await clear(context, is_expired)


async def _coro(context: Context) -> None:
    try:
        await sleep(3600)
        async with context.lock:
            await stop(context, True)
    except CancelledError:
        raise
    except Exception as error:
        logger.info("%s", error)


def update_timer(context: Context) -> None:
    if context.task is not None:
        context.task.cancel()
        context.task = None

    context.task = create_task(_coro(context))
