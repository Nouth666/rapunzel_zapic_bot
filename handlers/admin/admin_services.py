# -*- coding: utf-8 -*-
"""Управление категориями и услугами (прайс-лист) из админ-панели."""

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from database import queries as db
from keyboards.admin import (
    admin_categories_kb, admin_category_card_kb, admin_service_card_kb,
    confirm_delete_kb,
)
from utils.callbacks import AdminMenuCB, AdminCategoryCB, AdminServiceCB, ConfirmCB
from utils.states import CategoryForm, ServiceForm, ServiceEditField

router = Router(name="admin_services")

SERVICE_FIELD_LABELS = {
    "name": "название услуги",
    "price": "цену",
    "description": "описание",
}


# ==========================================================
# КАТЕГОРИИ
# ==========================================================

@router.callback_query(AdminMenuCB.filter(F.section == "services"))
async def cb_services_section(callback: CallbackQuery):
    categories = await db.get_categories()
    text = "💇 <b>Услуги и категории</b>\n\nВыберите категорию, чтобы посмотреть или изменить услуги:"
    try:
        await callback.message.edit_text(text, reply_markup=admin_categories_kb(categories))
    except Exception:
        await callback.message.answer(text, reply_markup=admin_categories_kb(categories))
    await callback.answer()


@router.callback_query(AdminCategoryCB.filter(F.action == "add"))
async def cb_category_add(callback: CallbackQuery, state: FSMContext):
    await state.set_state(CategoryForm.name)
    await callback.message.answer("Пришлите название новой категории услуг (например: «Массаж»).")
    await callback.answer()


@router.message(CategoryForm.name)
async def category_name_received(message: Message, state: FSMContext):
    await db.add_category(message.text.strip())
    await state.clear()
    categories = await db.get_categories()
    await message.answer(
        "✅ Категория добавлена!\n\n💇 <b>Услуги и категории</b>",
        reply_markup=admin_categories_kb(categories),
    )


@router.callback_query(AdminCategoryCB.filter(F.action == "view"))
async def cb_category_view(callback: CallbackQuery, callback_data: AdminCategoryCB):
    category = await db.get_category(callback_data.id)
    if not category:
        await callback.answer("Категория не найдена", show_alert=True)
        return
    services = await db.get_services_by_category(callback_data.id)
    text = f"📂 <b>{category['name']}</b>\n\nУслуги в этой категории:" if services else f"📂 <b>{category['name']}</b>\n\nВ категории пока нет услуг."
    try:
        await callback.message.edit_text(text, reply_markup=admin_category_card_kb(callback_data.id, services))
    except Exception:
        await callback.message.answer(text, reply_markup=admin_category_card_kb(callback_data.id, services))
    await callback.answer()


@router.callback_query(AdminCategoryCB.filter(F.action == "delete"))
async def cb_category_delete_confirm(callback: CallbackQuery, callback_data: AdminCategoryCB):
    await callback.message.edit_text(
        "Удалить эту категорию вместе со всеми услугами внутри неё?",
        reply_markup=confirm_delete_kb("delete_category", callback_data.id),
    )
    await callback.answer()


@router.callback_query(ConfirmCB.filter(F.action == "delete_category"))
async def cb_category_delete(callback: CallbackQuery, callback_data: ConfirmCB):
    await db.delete_category(callback_data.id)
    categories = await db.get_categories()
    await callback.message.edit_text(
        "🗑 Категория удалена.\n\n💇 <b>Услуги и категории</b>",
        reply_markup=admin_categories_kb(categories),
    )
    await callback.answer()


# ==========================================================
# УСЛУГИ
# ==========================================================

@router.callback_query(AdminServiceCB.filter(F.action == "add"))
async def cb_service_add(callback: CallbackQuery, callback_data: AdminServiceCB, state: FSMContext):
    await state.set_state(ServiceForm.name)
    await state.update_data(category_id=callback_data.category_id)
    await callback.message.answer("Введите название новой услуги.")
    await callback.answer()


@router.message(ServiceForm.name)
async def service_name_received(message: Message, state: FSMContext):
    await state.update_data(name=message.text.strip())
    await state.set_state(ServiceForm.price)
    await message.answer("Теперь укажите цену (например: «от 1500 ₽»).")


@router.message(ServiceForm.price)
async def service_price_received(message: Message, state: FSMContext):
    await state.update_data(price=message.text.strip())
    await state.set_state(ServiceForm.description)
    await message.answer("Добавьте короткое описание услуги (или отправьте «-», если не нужно).")


@router.message(ServiceForm.description)
async def service_description_received(message: Message, state: FSMContext):
    data = await state.get_data()
    description = "" if message.text.strip() == "-" else message.text.strip()
    await db.add_service(data["category_id"], data["name"], description, data["price"])
    await state.clear()
    category = await db.get_category(data["category_id"])
    services = await db.get_services_by_category(data["category_id"])
    await message.answer(
        f"✅ Услуга добавлена!\n\n📂 <b>{category['name']}</b>",
        reply_markup=admin_category_card_kb(data["category_id"], services),
    )


@router.callback_query(AdminServiceCB.filter(F.action == "view"))
async def cb_service_view(callback: CallbackQuery, callback_data: AdminServiceCB):
    service = await db.get_service(callback_data.id)
    if not service:
        await callback.answer("Услуга не найдена", show_alert=True)
        return
    text = (
        f"▫️ <b>{service['name']}</b>\n"
        f"Цена: {service['price']}\n"
        f"Описание: {service['description'] or '—'}"
    )
    await callback.message.edit_text(
        text, reply_markup=admin_service_card_kb(service["id"], service["category_id"])
    )
    await callback.answer()


@router.callback_query(AdminServiceCB.filter(F.action == "edit_field"))
async def cb_service_edit_field(callback: CallbackQuery, callback_data: AdminServiceCB, state: FSMContext):
    label = SERVICE_FIELD_LABELS.get(callback_data.field, callback_data.field)
    await state.set_state(ServiceEditField.waiting_value)
    await state.update_data(service_id=callback_data.id, field=callback_data.field)
    await callback.message.answer(f"Пришлите новое значение для поля «{label}».")
    await callback.answer()


@router.message(ServiceEditField.waiting_value)
async def service_field_value_received(message: Message, state: FSMContext):
    data = await state.get_data()
    service_id, field = data["service_id"], data["field"]
    if field == "price":
        await db.update_service_price(service_id, message.text.strip())
    elif field == "description":
        await db.update_service_description(service_id, message.text.strip())
    elif field == "name":
        await db.update_service_name(service_id, message.text.strip())
    await state.clear()
    service = await db.get_service(service_id)
    text = (
        f"✅ Сохранено!\n\n▫️ <b>{service['name']}</b>\n"
        f"Цена: {service['price']}\n"
        f"Описание: {service['description'] or '—'}"
    )
    await message.answer(text, reply_markup=admin_service_card_kb(service["id"], service["category_id"]))


@router.callback_query(AdminServiceCB.filter(F.action == "delete"))
async def cb_service_delete_confirm(callback: CallbackQuery, callback_data: AdminServiceCB):
    await callback.message.edit_text(
        "Удалить эту услугу?", reply_markup=confirm_delete_kb("delete_service", callback_data.id)
    )
    await callback.answer()


@router.callback_query(ConfirmCB.filter(F.action == "delete_service"))
async def cb_service_delete(callback: CallbackQuery, callback_data: ConfirmCB):
    service = await db.get_service(callback_data.id)
    category_id = service["category_id"] if service else None
    await db.delete_service(callback_data.id)
    if category_id:
        category = await db.get_category(category_id)
        services = await db.get_services_by_category(category_id)
        await callback.message.edit_text(
            f"🗑 Услуга удалена.\n\n📂 <b>{category['name']}</b>",
            reply_markup=admin_category_card_kb(category_id, services),
        )
    else:
        categories = await db.get_categories()
        await callback.message.edit_text("🗑 Услуга удалена.", reply_markup=admin_categories_kb(categories))
    await callback.answer()
