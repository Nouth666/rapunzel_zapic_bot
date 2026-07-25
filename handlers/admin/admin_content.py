# -*- coding: utf-8 -*-
"""Управление отзывами, акциями, FAQ и портфолио работ из админ-панели."""

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from database import queries as db
from keyboards.admin import (
    admin_review_published_kb, admin_promo_card_kb, admin_promotions_add_kb,
    admin_faq_kb, admin_portfolio_kb, admin_back_kb,
)
from utils.callbacks import AdminMenuCB, AdminReviewCB, AdminPromoCB, AdminFaqCB, AdminPortfolioCB
from utils.states import PromoForm, FaqForm, PortfolioForm

router = Router(name="admin_content")


# ==========================================================
# ОТЗЫВЫ (МОДЕРАЦИЯ)
# ==========================================================

@router.callback_query(AdminMenuCB.filter(F.section == "reviews"))
async def cb_reviews_section(callback: CallbackQuery):
    from keyboards.admin import admin_review_moderation_kb

    pending = await db.get_pending_reviews()
    approved = await db.get_reviews(approved_only=True)
    await callback.message.edit_text(
        f"⭐ <b>Отзывы</b>\n\nНа модерации: {len(pending)}\nОпубликовано: {len(approved)}",
        reply_markup=admin_back_kb(),
    )
    for r in pending:
        text = f"🆕 <b>Отзыв на модерацию</b>\n👤 {r['author_name']}\n\n{r['text']}"
        if r["photo_file_id"]:
            await callback.message.answer_photo(
                r["photo_file_id"], caption=text, reply_markup=admin_review_moderation_kb(r["id"])
            )
        else:
            await callback.message.answer(text, reply_markup=admin_review_moderation_kb(r["id"]))
    await callback.answer()


@router.callback_query(AdminReviewCB.filter(F.action == "approve"))
async def cb_review_approve(callback: CallbackQuery, callback_data: AdminReviewCB):
    await db.approve_review(callback_data.id)
    await callback.answer("Отзыв опубликован ✅", show_alert=True)
    try:
        await callback.message.edit_reply_markup(
            reply_markup=admin_review_published_kb(callback_data.id)
        )
    except Exception:
        pass


@router.callback_query(AdminReviewCB.filter(F.action == "delete"))
async def cb_review_delete(callback: CallbackQuery, callback_data: AdminReviewCB):
    await db.delete_review(callback_data.id)
    await callback.answer("Отзыв удалён 🗑", show_alert=True)
    try:
        await callback.message.delete()
    except Exception:
        pass


# ==========================================================
# АКЦИИ
# ==========================================================

@router.callback_query(AdminMenuCB.filter(F.section == "promotions"))
async def cb_promotions_section(callback: CallbackQuery):
    promos = await db.get_promotions(active_only=False)
    await callback.message.edit_text(
        f"🎁 <b>Акции</b>\n\nВсего акций: {len(promos)}", reply_markup=admin_promotions_add_kb()
    )
    for p in promos:
        status = "✅ опубликована" if p["is_active"] else "🚫 скрыта"
        text = f"🎁 <b>{p['title']}</b> ({status})\n\n{p['text']}"
        if p["photo_file_id"]:
            await callback.message.answer_photo(
                p["photo_file_id"], caption=text, reply_markup=admin_promo_card_kb(p["id"], p["is_active"])
            )
        else:
            await callback.message.answer(text, reply_markup=admin_promo_card_kb(p["id"], p["is_active"]))
    await callback.answer()


@router.callback_query(AdminMenuCB.filter(F.section == "promotions_add"))
async def cb_promo_add_start(callback: CallbackQuery, state: FSMContext):
    await state.set_state(PromoForm.title)
    await callback.message.answer("Введите заголовок акции (например: «Скидка 20% на маникюр»).")
    await callback.answer()


@router.message(PromoForm.title)
async def promo_title_received(message: Message, state: FSMContext):
    await state.update_data(title=message.text.strip())
    await state.set_state(PromoForm.text)
    await message.answer("Опишите условия акции текстом.")


@router.message(PromoForm.text)
async def promo_text_received(message: Message, state: FSMContext):
    await state.update_data(text=message.text.strip())
    await state.set_state(PromoForm.photo)
    await message.answer("Пришлите фото для акции или отправьте «-», если фото не нужно.")


@router.message(PromoForm.photo, F.photo)
async def promo_photo_received(message: Message, state: FSMContext):
    data = await state.get_data()
    await db.add_promotion(data["title"], data["text"], message.photo[-1].file_id)
    await state.clear()
    await message.answer("✅ Акция добавлена и опубликована!", reply_markup=admin_back_kb())


@router.message(PromoForm.photo, F.text == "-")
async def promo_photo_skipped(message: Message, state: FSMContext):
    data = await state.get_data()
    await db.add_promotion(data["title"], data["text"], None)
    await state.clear()
    await message.answer("✅ Акция добавлена и опубликована!", reply_markup=admin_back_kb())


@router.callback_query(AdminPromoCB.filter(F.action == "toggle"))
async def cb_promo_toggle(callback: CallbackQuery, callback_data: AdminPromoCB):
    await db.toggle_promotion(callback_data.id)
    promo = None
    for p in await db.get_promotions(active_only=False):
        if p["id"] == callback_data.id:
            promo = p
            break
    if promo:
        await callback.message.edit_reply_markup(
            reply_markup=admin_promo_card_kb(promo["id"], promo["is_active"])
        )
    await callback.answer("Статус акции обновлён")


@router.callback_query(AdminPromoCB.filter(F.action == "delete"))
async def cb_promo_delete(callback: CallbackQuery, callback_data: AdminPromoCB):
    await db.delete_promotion(callback_data.id)
    await callback.answer("Акция удалена 🗑", show_alert=True)
    try:
        await callback.message.delete()
    except Exception:
        pass


# ==========================================================
# FAQ
# ==========================================================

@router.callback_query(AdminMenuCB.filter(F.section == "faq"))
async def cb_faq_section(callback: CallbackQuery):
    items = await db.get_faq()
    await callback.message.edit_text(
        f"❓ <b>FAQ</b>\n\nВопросов в базе: {len(items)}\nНажмите на вопрос, чтобы удалить его.",
        reply_markup=admin_faq_kb(items),
    )
    await callback.answer()


@router.callback_query(AdminMenuCB.filter(F.section == "faq_add"))
async def cb_faq_add_start(callback: CallbackQuery, state: FSMContext):
    await state.set_state(FaqForm.question)
    await callback.message.answer("Введите текст вопроса.")
    await callback.answer()


@router.message(FaqForm.question)
async def faq_question_received(message: Message, state: FSMContext):
    await state.update_data(question=message.text.strip())
    await state.set_state(FaqForm.answer)
    await message.answer("Теперь введите ответ на этот вопрос.")


@router.message(FaqForm.answer)
async def faq_answer_received(message: Message, state: FSMContext):
    data = await state.get_data()
    await db.add_faq(data["question"], message.text.strip())
    await state.clear()
    items = await db.get_faq()
    await message.answer(
        "✅ Вопрос добавлен!\n\n❓ <b>FAQ</b>", reply_markup=admin_faq_kb(items)
    )


@router.callback_query(AdminFaqCB.filter(F.action == "delete"))
async def cb_faq_delete(callback: CallbackQuery, callback_data: AdminFaqCB):
    await db.delete_faq(callback_data.id)
    items = await db.get_faq()
    await callback.message.edit_text(
        "🗑 Вопрос удалён.\n\n❓ <b>FAQ</b>", reply_markup=admin_faq_kb(items)
    )
    await callback.answer()


# ==========================================================
# ПОРТФОЛИО (Наши работы)
# ==========================================================

@router.callback_query(AdminMenuCB.filter(F.section == "portfolio"))
async def cb_portfolio_section(callback: CallbackQuery):
    items = await db.get_portfolio()
    await callback.message.edit_text(
        f"📸 <b>Наши работы</b>\n\nФото в разделе: {len(items)}",
        reply_markup=admin_portfolio_kb(items),
    )
    await callback.answer()


@router.callback_query(AdminPortfolioCB.filter(F.action == "add"))
async def cb_portfolio_add_start(callback: CallbackQuery, state: FSMContext):
    await state.set_state(PortfolioForm.photo)
    await callback.message.answer("Пришлите фото работы.")
    await callback.answer()


@router.message(PortfolioForm.photo, F.photo)
async def portfolio_photo_received(message: Message, state: FSMContext):
    await state.update_data(photo_file_id=message.photo[-1].file_id)
    await state.set_state(PortfolioForm.caption)
    await message.answer("Добавьте подпись к фото (или отправьте «-», если не нужна).")


@router.message(PortfolioForm.caption)
async def portfolio_caption_received(message: Message, state: FSMContext):
    data = await state.get_data()
    caption = "" if message.text.strip() == "-" else message.text.strip()
    await db.add_portfolio_item(data["photo_file_id"], caption)
    await state.clear()
    await message.answer("✅ Фото добавлено в раздел «Наши работы»!", reply_markup=admin_back_kb())


@router.callback_query(AdminPortfolioCB.filter(F.action == "delete"))
async def cb_portfolio_delete(callback: CallbackQuery, callback_data: AdminPortfolioCB):
    await db.delete_portfolio_item(callback_data.id)
    items = await db.get_portfolio()
    await callback.message.edit_text(
        f"🗑 Фото удалено.\n\n📸 <b>Наши работы</b>\n\nФото в разделе: {len(items)}",
        reply_markup=admin_portfolio_kb(items),
    )
    await callback.answer()
