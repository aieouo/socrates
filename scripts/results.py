from asyncio import run

from sqlalchemy import delete

from src.db.models import Result
from src.settings import ADMINS, ASYNC_SESSION


class ResultScript:
    @classmethod
    async def delete(cls) -> None:
        async with ASYNC_SESSION.begin() as session:
            statement = delete(Result).where(Result.user_id.in_(ADMINS))
            result = await session.execute(statement)

            print(result.rowcount)


async def main() -> None:
    await ResultScript.delete()


if __name__ == "__main__":
    run(main())
