# -*- coding: utf-8 -*-
"""Главное меню админ-панели, настройки/график, база клиентов, рассылки."""

import asyncio

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

import config
from database import queries as db
from keyboards.admin import (
    admin_main_menu_kb, admin_back_kb, admin_schedule_kb,
    admin_broadcast_confirm_kb, admin_contacts_kb,
)
from utils.callbacks import AdminMenuCB, AdminScheduleCB, AdminBroadcastCB, AdminContactsCB
from utils.states import ScheduleForm, BroadcastForm, ContactsForm

router = Router(name="admin_menu")


def is_admin(user_id: int) -> bool:
    return user_id in config.ADMIN_IDS


@router.message(Command("admin"))
async def cmd_admin(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return  # обычным клиентам ничего не показываем и не сообщаем о существовании панели
    await state.clear()
    await message.answer(
        f"🔐 <b>Админ-панель салона «{config.SALON_NAME}»</b>\n\n"
        "Отсюда можно управлять всем ботом: услугами, ценами, "
        "графиком, отзывами, акциями и рассылками.",
        reply_markup=admin_main_menu_kb(),
    )


@router.callback_query(AdminMenuCB.filter(F.section == "main"))
async def cb_admin_main(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        await callback.answer()
        return
    await state.clear()
    await callback.message.edit_text(
        f"🔐 <b>Админ-панель салона «{config.SALON_NAME}»</b>\n\nВыберите раздел:",
        reply_markup=admin_main_menu_kb(),
    )
    await callback.answer()


# ==========================================================
# ГРАФИК И НАСТРОЙКИ
# ==========================================================

@router.callback_query(AdminMenuCB.filter(F.section == "schedule"))
async def cb_admin_schedule(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer()
        return
    working_hours = await db.get_setting("working_hours")
    closed_note = await db.get_setting("closed_dates_note") or "не задано"
    booking_url = await db.get_setting("booking_url")
    text = (
        "🗓 <b>График и настройки</b>\n\n"
        f"🕒 Часы работы салона: {working_hours}\n"
        f"📌 Объявление о выходных: {closed_note}\n"
        f"🔗 Ссылка на онлайн-запись: {booking_url}\n\n"
        "Что хотите изменить?"
    )
    await callback.message.edit_text(text, reply_markup=admin_schedule_kb())
    await callback.answer()


@router.callback_query(AdminScheduleCB.filter(F.action == "working_hours"))
async def cb_edit_working_hours(callback: CallbackQuery, state: FSMContext):
    await state.set_state(ScheduleForm.working_hours)
    await callback.message.answer(
        "Пришлите новый текст часов работы салона.\n"
        "Например: <i>Ежедневно с 10:00 до 20:00, без выходных</i>"
    )
    await callback.answer()


@router.message(ScheduleForm.working_hours)
async def save_working_hours(message: Message, state: FSMContext):
    await db.set_setting("working_hours", message.text)
    await state.clear()
    await message.answer("✅ Часы работы обновлены!", reply_markup=admin_back_kb())


@router.callback_query(AdminScheduleCB.filter(F.action == "closed_note"))
async def cb_edit_closed_note(callback: CallbackQuery, state: FSMContext):
    await state.set_state(ScheduleForm.closed_note)
    await callback.message.answer(
        "Пришлите текст объявления о выходных днях или закрытии записи "
        "(например: «29 декабря — 3 января салон не работает»).\n"
        "Чтобы убрать объявление, отправьте один пробел."
    )
    await callback.answer()


@router.message(ScheduleForm.closed_note)
async def save_closed_note(message: Message, state: FSMContext):
    value = message.text.strip()
    await db.set_setting("closed_dates_note", value)
    await state.clear()
    await message.answer("✅ Объявление обновлено!", reply_markup=admin_back_kb())


@router.callback_query(AdminScheduleCB.filter(F.action == "booking_url"))
async def cb_edit_booking_url(callback: CallbackQuery, state: FSMContext):
    await state.set_state(ScheduleForm.booking_url)
    await callback.message.answer("Пришлите новую ссылку на сервис онлайн-записи.")
    await callback.answer()


@router.message(ScheduleForm.booking_url)
async def save_booking_url(message: Message, state: FSMContext):
    await db.set_setting("booking_url", message.text.strip())
    await state.clear()
    await message.answer("✅ Ссылка на онлайн-запись обновлена!", reply_markup=admin_back_kb())


# ==========================================================
# КОНТАКТЫ
# ==========================================================

CONTACT_FIELD_LABELS = {
    "city": "город",
    "address": "адрес",
    "phone": "телефон",
    "telegram_url": "ссылку на Telegram",
    "vk_url": "ссылку на ВКонтакте",
    "max_url": "ссылку на MAX",
    "instagram_url": "ссылку на Instagram",
}


async def _render_contacts_text() -> str:
    city = await db.get_setting("city", config.SALON_CITY)
    address = await db.get_setting("address", config.SALON_ADDRESS)
    phone = await db.get_setting("phone", config.SALON_PHONE)
    telegram_url = await db.get_setting("telegram_url", config.SALON_TELEGRAM_URL)
    vk_url = await db.get_setting("vk_url", config.SALON_VK_URL)
    max_url = await db.get_setting("max_url", config.SALON_MAX_URL)
    instagram_url = await db.get_setting("instagram_url", config.SALON_INSTAGRAM_URL)
    return (
        "📞 <b>Контакты</b>\n\n"
        f"🏙 Город: {city}\n"
        f"📍 Адрес: {address}\n"
        f"☎️ Телефон: {phone}\n"
        f"✈️ Telegram: {telegram_url}\n"
        f"🔵 ВКонтакте: {vk_url}\n"
        f"🟣 MAX: {max_url}\n"
        f"📷 Instagram: {instagram_url}\n\n"
        "Что хотите изменить?"
    )


@router.callback_query(AdminMenuCB.filter(F.section == "contacts"))
async def cb_admin_contacts(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer()
        return
    text = await _render_contacts_text()
    try:
        await callback.message.edit_text(text, reply_markup=admin_contacts_kb())
    except Exception:
        await callback.message.answer(text, reply_markup=admin_contacts_kb())
    await callback.answer()


@router.callback_query(AdminContactsCB.filter())
async def cb_admin_contacts_edit(callback: CallbackQuery, callback_data: AdminContactsCB, state: FSMContext):
    label = CONTACT_FIELD_LABELS.get(callback_data.field, callback_data.field)
    await state.set_state(ContactsForm.waiting_value)
    await state.update_data(field=callback_data.field)
    hint = ""
    if callback_data.field == "phone":
        hint = "\nМожно писать в любом формате, например: +7 980 510 22 88 — кнопка «Позвонить» подстроится сама."
    await callback.message.answer(f"Пришлите новое значение для поля «{label}».{hint}")
    await callback.answer()


@router.message(ContactsForm.waiting_value)
async def contacts_field_value_received(message: Message, state: FSMContext):
    data = await state.get_data()
    field = data["field"]
    value = message.text.strip()
    await db.set_setting(field, value)

    if field == "phone":
        # Автоматически формируем ссылку tel: из введённого телефона,
        # чтобы кнопка «Позвонить» всегда вела на актуальный номер.
        digits = "".join(ch for ch in value if ch.isdigit())
        if digits.startswith("8") and len(digits) == 11:
            digits = "7" + digits[1:]
        phone_link = f"tel:+{digits}" if digits else config.SALON_PHONE_LINK
        await db.set_setting("phone_link", phone_link)

    await state.clear()
    text = await _render_contacts_text()
    await message.answer("✅ Изменения сохранены!")
    await message.answer(text, reply_markup=admin_contacts_kb())


# ==========================================================
# БАЗА КЛИЕНТОВ
# ==========================================================

@router.callback_query(AdminMenuCB.filter(F.section == "clients"))
async def cb_admin_clients(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer()
        return
    clients = await db.get_all_clients()
    count = len(clients)
    lines = [f"👥 <b>База клиентов</b>\n\nВсего клиентов: {count}\n"]
    for c in clients[:30]:
        uname = f"@{c['username']}" if c["username"] else "—"
        phone = c["phone"] or "не указан"
        lines.append(f"• {c['full_name'] or 'Без имени'} ({uname}), тел.: {phone}")
    if count > 30:
        lines.append(f"\n…и ещё {count - 30} клиентов")
    await callback.message.edit_text("\n".join(lines), reply_markup=admin_back_kb())
    await callback.answer()


# ==========================================================
# РАССЫЛКИ
# ==========================================================

@router.callback_query(AdminMenuCB.filter(F.section == "mailing"))
async def cb_admin_mailing(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        await callback.answer()
        return
    count = await db.get_clients_count()
    await state.set_state(BroadcastForm.content)
    await callback.message.edit_text(
        f"📢 <b>Рассылка</b>\n\n"
        f"Сообщение получат {count} клиентов, которые уже писали боту.\n\n"
        "Пришлите текст рассылки (можно с фото — прикрепите фото и подпишите текстом)."
    )
    await callback.answer()


@router.message(BroadcastForm.content)
async def broadcast_content_received(message: Message, state: FSMContext):
    if message.photo:
        await state.update_data(text=message.caption or "", photo_file_id=message.photo[-1].file_id)
    else:
        await state.update_data(text=message.text or "", photo_file_id=None)
    await state.set_state(BroadcastForm.confirm)

    data = await state.get_data()
    preview = data["text"] or "(без текста)"
    await message.answer(f"Проверьте текст рассылки:\n\n{preview}", reply_markup=admin_broadcast_confirm_kb())


@router.callback_query(BroadcastForm.confirm, AdminBroadcastCB.filter(F.action == "cancel"))
async def broadcast_cancel(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("❌ Рассылка отменена.", reply_markup=admin_back_kb())
    await callback.answer()


@router.callback_query(BroadcastForm.confirm, AdminBroadcastCB.filter(F.action == "confirm"))
async def broadcast_confirm(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    await state.clear()
    text = data.get("text") or ""
    photo_file_id = data.get("photo_file_id")

    client_ids = await db.get_all_client_ids()
    await callback.message.edit_text(f"⏳ Отправляю рассылку {len(client_ids)} клиентам...")

    sent, failed = 0, 0
    for client_id in client_ids:
        try:
            if photo_file_id:
                await callback.bot.send_photo(client_id, photo_file_id, caption=text)
            else:
                await callback.bot.send_message(client_id, text)
            sent += 1
        except Exception:
            failed += 1
        await asyncio.sleep(0.05)  # бережём лимиты Telegram API

    await callback.message.answer(
        f"✅ Рассылка завершена!\nДоставлено: {sent}\nНе доставлено: {failed}",
        reply_markup=admin_back_kb(),
    )
    await callback.answer()
