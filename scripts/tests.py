from asyncio import run, to_thread
from json import dumps, load

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from src.db.models import Task, Test
from src.settings import ASYNC_SESSION, Paths


class TestScript:
    @classmethod
    def _func(cls, test_name: str, obj: dict[int, dict[str, str]]) -> None:
        with open(Paths.TEST_DIR / test_name, "w", encoding="utf-8") as file:
            file.write(dumps(obj, ensure_ascii=False, indent=2))

    @classmethod
    async def backup(cls) -> None:
        Paths.TEST_DIR.mkdir(parents=True, exist_ok=True)

        async with ASYNC_SESSION() as session:
            statement = select(Test).options(selectinload(Test.tasks)).order_by(Test.id)
            result = await session.scalars(statement)

            for test in result:
                data = {
                    task.id: {
                        "0": task.question,
                        "1": task.option1,
                        "2": task.option2,
                        "3": task.option3,
                        "4": task.option4,
                    }
                    for task in sorted(test.tasks, key=lambda t: t.id)
                }

                await to_thread(cls._func, f"{test.id:02}_{test.name}.json", data)

    @classmethod
    async def reupload(cls) -> None:
        async with ASYNC_SESSION.begin() as session:
            for path in sorted(Paths.TEST_DIR.glob("*.json"), key=lambda p: p.stem):
                _, test_name = path.stem.split("_", 1)

                statement = select(Test).where(Test.name == test_name)
                result = await session.execute(statement)
                test = result.scalar_one_or_none()

                if test is None:
                    test = Test(name=test_name)
                    session.add(test)
                    await session.flush()

                    with open(path, encoding="utf-8") as file:
                        data = load(file)

                    for _, task in data.items():
                        session.add(
                            Task(
                                question=task["0"],
                                option1=task["1"],
                                option2=task["2"],
                                option3=task["3"],
                                option4=task["4"],
                                test_id=test.id,
                            )
                        )


async def main() -> None:
    pass


if __name__ == "__main__":
    run(main())
