import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.types import Message

from config import settings
from db import add_note, delete_note, edit_note, get_notes

bot = Bot(token=settings.bot_token)
dp = Dispatcher()

HELP = (
    "TODO-бот\n"
    "/add <текст> - добавить заметку\n"
    "/list - показать заметки\n"
    "/edit <id> <текст> - изменить заметку\n"
    "/delete <id> - удалить заметку"
)


@dp.message(CommandStart())
async def cmd_start(message: Message) -> None:
    await message.answer(HELP)


@dp.message(Command("add"))
async def cmd_add(message: Message, command: CommandObject) -> None:
    if not command.args:
        await message.answer("Формат: /add <текст>")
        return
    note_id = add_note(message.from_user.id, command.args)
    await message.answer(f"Заметка #{note_id} добавлена")


@dp.message(Command("list"))
async def cmd_list(message: Message) -> None:
    user_notes = get_notes(message.from_user.id)
    if not user_notes:
        await message.answer("Заметок нет")
        return
    text = "\n".join(f"#{note_id}: {text}" for note_id, text in user_notes.items())
    await message.answer(text)


@dp.message(Command("edit"))
async def cmd_edit(message: Message, command: CommandObject) -> None:
    parts = (command.args or "").split(maxsplit=1)
    if len(parts) != 2 or not parts[0].isdigit():
        await message.answer("Формат: /edit <id> <текст>")
        return
    note_id, text = int(parts[0]), parts[1]
    if not edit_note(message.from_user.id, note_id, text):
        await message.answer(f"Заметка #{note_id} не найдена")
        return
    await message.answer(f"Заметка #{note_id} изменена")


@dp.message(Command("delete"))
async def cmd_delete(message: Message, command: CommandObject) -> None:
    if not command.args or not command.args.isdigit():
        await message.answer("Формат: /delete <id>")
        return
    note_id = int(command.args)
    if not delete_note(message.from_user.id, note_id):
        await message.answer(f"Заметка #{note_id} не найдена")
        return
    await message.answer(f"Заметка #{note_id} удалена")


async def main() -> None:
    logging.basicConfig(level=logging.INFO)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
