# -*- coding: utf-8 -*-
"""Отзывы, FAQ, акции, онлайн-запись, контакты и соцсети - клиентская часть."""

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

import config
from database import queries as db
from keyboards.client import (
    BTN_BOOKING, BTN_REVIEWS, BTN_FAQ, BTN_CONTACTS, BTN_PROMOTIONS, BTN_SOCIAL,
    booking_inline_kb, faq_list_kb, reviews_kb, skip_photo_kb, back_kb,
    contacts_kb, social_kb,
)
from utils.callbacks import NavCB, FaqItemCB, ReviewAddCB
from utils.states import ClientReviewForm

router = Router(name="client_content")


async def _safe_delete(message: Message):
    try:
        await message.delete()
    except Exception:
        pass


# ==========================================================
# ОНЛАЙН-ЗАПИСЬ
# ==========================================================

@router.message(F.text == BTN_BOOKING)
async def booking_entry(message: Message):
    booking_url = await db.get_setting("booking_url", config.DEFAULT_BOOKING_URL)
    closed_note = await db.get_setting("closed_dates_note", "")
    text = (
        "🗓 <b>Онлайн-запись</b>\n\n"
        "Нажмите кнопку ниже, чтобы выбрать услугу, дату и время "
        "в нашей системе онлайн-записи.\n\n"
        f"📞 Также вы можете позвонить нам: {config.SALON_PHONE}"
    )
    if closed_note:
        text += f"\n\n⚠️ {closed_note}"
    await message.answer(text, reply_markup=booking_inline_kb(booking_url))


@router.callback_query(NavCB.filter(F.to == "booking"))
async def cb_booking(callback: CallbackQuery):
    await _safe_delete(callback.message)
    await booking_entry(callback.message)
    await callback.answer()


# ==========================================================
# АКЦИИ
# ==========================================================

@router.message(F.text == BTN_PROMOTIONS)
async def promotions_entry(message: Message):
    promos = await db.get_promotions(active_only=True)
    if not promos:
        await message.answer(
            "Сейчас активных акций нет, но они обязательно скоро появятся 🎁",
            reply_markup=back_kb("main_menu"),
        )
        return
    await message.answer("🎁 <b>Актуальные акции и предложения:</b>")
    for p in promos:
        text = f"🎁 <b>{p['title']}</b>\n\n{p['text']}"
        if p["photo_file_id"]:
            await message.answer_photo(p["photo_file_id"], caption=text)
        else:
            await message.answer(text)
    await message.answer("Следите за новыми акциями в этом разделе!", reply_markup=back_kb("main_menu"))


@router.callback_query(NavCB.filter(F.to == "promotions"))
async def cb_promotions(callback: CallbackQuery):
    await _safe_delete(callback.message)
    await promotions_entry(callback.message)
    await callback.answer()


# ==========================================================
# FAQ
# ==========================================================

@router.message(F.text == BTN_FAQ)
async def faq_entry(message: Message):
    items = await db.get_faq()
    if not items:
        await message.answer("Раздел FAQ пока пуст.", reply_markup=back_kb("main_menu"))
        return
    await message.answer(
        "❓ <b>Часто задаваемые вопросы</b>\n\nВыберите вопрос:",
        reply_markup=faq_list_kb(items),
    )


@router.callback_query(NavCB.filter(F.to == "faq"))
async def cb_faq(callback: CallbackQuery):
    await _safe_delete(callback.message)
    await faq_entry(callback.message)
    await callback.answer()


@router.callback_query(FaqItemCB.filter())
async def cb_faq_item(callback: CallbackQuery, callback_data: FaqItemCB):
    items = await db.get_faq()
    item = next((i for i in items if i["id"] == callback_data.id), None)
    if not item:
        await callback.answer("Вопрос не найден", show_alert=True)
        return
    text = f"❔ <b>{item['question']}</b>\n\n{item['answer']}"
    await _safe_delete(callback.message)
    await callback.message.answer(text, reply_markup=back_kb("faq", "⬅️ Ко всем вопросам"))
    await callback.answer()


# ==========================================================
# ОТЗЫВЫ
# ==========================================================

@router.message(F.text == BTN_REVIEWS)
async def reviews_entry(message: Message):
    reviews = await db.get_reviews(approved_only=True)
    if reviews:
        await message.answer(f"⭐ <b>Отзывы наших гостей</b> ({len(reviews)}):")
        for r in reviews[:10]:
            text = f"⭐ <b>{r['author_name']}</b>\n{r['text']}"
            if r["photo_file_id"]:
                await message.answer_photo(r["photo_file_id"], caption=text)
            else:
                await message.answer(text)
    else:
        await message.answer("Пока отзывов нет, будьте первыми! ⭐")
    await message.answer(
        "Поделитесь впечатлением о нашей студии — это очень важно для нас 💛",
        reply_markup=reviews_kb(),
    )


@router.callback_query(NavCB.filter(F.to == "reviews"))
async def cb_reviews(callback: CallbackQuery):
    await _safe_delete(callback.message)
    await reviews_entry(callback.message)
    await callback.answer()


@router.callback_query(ReviewAddCB.filter(F.action == "start"))
async def cb_review_start(callback: CallbackQuery, state: FSMContext):
    await state.set_state(ClientReviewForm.text)
    await callback.message.answer(
        "✍️ Напишите ваш отзыв текстом. После этого сможете приложить фото (необязательно)."
    )
    await callback.answer()


@router.message(ClientReviewForm.text)
async def review_text_entered(message: Message, state: FSMContext):
    await state.update_data(text=message.text, photo_file_id=None)
    await state.set_state(ClientReviewForm.photo)
    await message.answer(
        "Спасибо! Хотите приложить фото к отзыву? Пришлите фото или нажмите «Пропустить».",
        reply_markup=skip_photo_kb(),
    )


@router.message(ClientReviewForm.photo, F.photo)
async def review_photo_entered(message: Message, state: FSMContext):
    data = await state.get_data()
    await _finish_review(message, state, data["text"], message.photo[-1].file_id)


@router.callback_query(ClientReviewForm.photo, ReviewAddCB.filter(F.action == "skip_photo"))
async def review_photo_skipped(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    await _finish_review(callback.message, state, data["text"], None)
    await callback.answer()


async def _finish_review(message: Message, state: FSMContext, text: str, photo_file_id):
    author_message = message.chat
    author_name = author_message.full_name if hasattr(author_message, "full_name") else "Гость"
    review_id = await db.add_review(author_name or "Гость", text, photo_file_id, is_approved=False)
    await state.clear()
    await message.answer(
        "Спасибо большое за отзыв! ✨ Он появится в этом разделе после проверки администратором.",
        reply_markup=back_kb("main_menu"),
    )
    # Уведомляем администраторов о новом отзыве на модерацию
    from keyboards.admin import admin_review_moderation_kb
    admin_text = f"🆕 <b>Новый отзыв на модерацию</b>\n\n👤 {author_name}\n\n{text}"
    for admin_id in config.ADMIN_IDS:
        try:
            if photo_file_id:
                await message.bot.send_photo(
                    admin_id, photo_file_id, caption=admin_text,
                    reply_markup=admin_review_moderation_kb(review_id),
                )
            else:
                await message.bot.send_message(
                    admin_id, admin_text, reply_markup=admin_review_moderation_kb(review_id)
                )
        except Exception:
            pass


# ==========================================================
# КОНТАКТЫ
# ==========================================================

@router.message(F.text == BTN_CONTACTS)
async def contacts_entry(message: Message):
    working_hours = await db.get_setting("working_hours", "Ежедневно с 10:00 до 20:00")
    city = await db.get_setting("city", config.SALON_CITY)
    address = await db.get_setting("address", config.SALON_ADDRESS)
    phone = await db.get_setting("phone", config.SALON_PHONE)
    telegram_url = await db.get_setting("telegram_url", config.SALON_TELEGRAM_URL)
    vk_url = await db.get_setting("vk_url", config.SALON_VK_URL)
    max_url = await db.get_setting("max_url", config.SALON_MAX_URL)
    instagram_url = await db.get_setting("instagram_url", config.SALON_INSTAGRAM_URL)
    text = (
        f"📞 <b>Контакты студии «{config.SALON_NAME}»</b>\n\n"
        f"🏙 Город: {city}\n"
        f"📍 Адрес: {address}\n"
        f"☎️ Телефон: {phone}\n"
        f"🕐 Часы работы: {working_hours}\n\n"
        "Нажмите на номер телефона выше, чтобы позвонить, или выберите соцсеть:"
    )
    await message.answer(
        text,
        reply_markup=contacts_kb(telegram_url, vk_url, max_url, instagram_url),
    )


@router.callback_query(NavCB.filter(F.to == "contacts"))
async def cb_contacts(callback: CallbackQuery):
    await _safe_delete(callback.message)
    await contacts_entry(callback.message)
    await callback.answer()


# ==========================================================
# НАШИ СОЦСЕТИ
# ==========================================================

@router.message(F.text == BTN_SOCIAL)
async def social_entry(message: Message):
    telegram_url = await db.get_setting("telegram_url", config.SALON_TELEGRAM_URL)
    vk_url = await db.get_setting("vk_url", config.SALON_VK_URL)
    max_url = await db.get_setting("max_url", config.SALON_MAX_URL)
    instagram_url = await db.get_setting("instagram_url", config.SALON_INSTAGRAM_URL)
    text = f"🌐 <b>Мы в социальных сетях</b>\n\nПодписывайтесь, чтобы не пропустить новости и акции студии «{config.SALON_NAME}»:"
    await message.answer(
        text,
        reply_markup=social_kb(telegram_url, vk_url, max_url, instagram_url),
    )


@router.callback_query(NavCB.filter(F.to == "social"))
async def cb_social(callback: CallbackQuery):
    await _safe_delete(callback.message)
    await social_entry(callback.message)
    await callback.answer()
