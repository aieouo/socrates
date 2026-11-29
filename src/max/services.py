from asyncio import CancelledError, create_task, sleep

from src.constants.texts import StatusText
from src.max.contexts import Context
from src.max.core import bot
from src.settings import logger


def _reset(context: Context) -> None:
    if context.timer is not None:
        if not context.timer.cancelled():
            context.timer.cancel()
        context.timer = None


async def clear(context: Context) -> None:
    logger.info("%s | %s | clear", context.user, context.stage)

    if context.notice_id:
        await bot.edit_message(context.notice_id, context.exit_notice)

    _reset(context)

    await context.clear()


async def stop(context: Context) -> None:
    context.status = StatusText.STOPPED

    if context.message_id:
        await bot.edit_message(context.message_id, StatusText.STOP, [])

    await clear(context)


async def _coro(context: Context) -> None:
    try:
        await sleep(3600)
        async with context.lock:
            await stop(context)
    except CancelledError:
        raise
    except Exception as error:
        logger.info("%s", error)


def update_timer(context: Context) -> None:
    _reset(context)
    context.timer = create_task(_coro(context))
