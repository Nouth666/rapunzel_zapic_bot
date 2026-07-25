# -*- coding: utf-8 -*-
"""Обработка команды /start и главного меню."""

from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

import config
from database import queries as db
from keyboards.client import main_menu_kb
from utils.callbacks import NavCB

router = Router(name="client_start")


WELCOME_TEXT_TEMPLATE = (
    "✨ <b>Добро пожаловать в студию красоты «{name}»!</b>\n\n"
    "{tagline}\n\n"
    "Мы находимся в г. {city}, по адресу: {address}.\n"
    "Работаем каждый день с 10:00 до 20:00.\n\n"
    "Выберите нужный раздел в меню ниже 👇"
)


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    await db.upsert_client(
        telegram_id=message.from_user.id,
        username=message.from_user.username or "",
        full_name=message.from_user.full_name or "",
    )
    city = await db.get_setting("city", config.SALON_CITY)
    address = await db.get_setting("address", config.SALON_ADDRESS)
    welcome_text = WELCOME_TEXT_TEMPLATE.format(
        name=config.SALON_NAME,
        tagline=config.BRAND_TAGLINE,
        city=city,
        address=address,
    )
    await message.answer(welcome_text, reply_markup=main_menu_kb())


@router.callback_query(NavCB.filter(F.to == "main_menu"))
async def cb_main_menu(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(
        f"🏠 Главное меню студии «{config.SALON_NAME}». Выберите раздел:",
        reply_markup=main_menu_kb(),
    )
    await callback.answer()
