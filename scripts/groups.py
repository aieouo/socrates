from asyncio import run
from json import dumps

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from src.db.models import Group, Student
from src.settings import ASYNC_SESSION, Paths


class GroupScript:
    @classmethod
    async def all(cls) -> None:
        async with ASYNC_SESSION() as session:
            statement = select(Group).order_by(Group.name)
            result = await session.scalars(statement)

            for group in result:
                print(group.name)

    @classmethod
    async def backup(cls) -> None:
        Paths.GROUPS.parent.mkdir(exist_ok=True)

        async with ASYNC_SESSION() as session:
            statement = select(Group).options(selectinload(Group.students)).order_by(Group.name)
            result = await session.scalars(statement)

            obj = {group.name: [student.name for student in group.students] for group in result}

        with open(Paths.GROUPS, "w", encoding="utf-8") as file:
            file.write(dumps(obj, ensure_ascii=False, indent=2))

    @classmethod
    async def create(cls, groups: dict[str, list[str]]) -> None:
        async with ASYNC_SESSION.begin() as session:
            for group_name, students in groups.items():
                statement = select(Group).where(Group.name == group_name)
                result = await session.execute(statement)
                group = result.scalar_one_or_none()

                if group is None:
                    group = Group(name=group_name)
                    session.add(group)

                for student_name in students:
                    statement = select(Student).where(Student.name == student_name, Student.group == group)
                    result = await session.execute(statement)
                    student = result.scalar_one_or_none()

                    if student is None:
                        student = Student(name=student_name, group=group)
                        session.add(student)

    @classmethod
    async def delete(cls, group_name: str) -> None:
        async with ASYNC_SESSION.begin() as session:
            statement = select(Group).where(Group.name == group_name)
            group = await session.scalar(statement)

            if group:
                await session.delete(group)


async def main() -> None:
    await GroupScript.all()


if __name__ == "__main__":
    run(main())
