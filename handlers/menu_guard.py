# -*- coding: utf-8 -*-
"""
Общий "предохранитель" главного меню.

Проблема, которую решает этот файл: если пользователь застрял в середине
какого-то незавершённого диалога (например, начал писать отзыв, админ начал
редактировать акцию или контакты, но не закончил), а вместо продолжения
нажимает одну из кнопок главного меню - без этого предохранителя нажатие
"проглатывается" тем же диалогом и кнопка выглядит так, будто ничего не делает.

Этот роутер регистрируется В САМОМ НАЧАЛЕ (раньше всех остальных, включая
админ-роутеры), поэтому нажатие любой кнопки главного меню перехватывается
первым: любое незавершённое состояние сбрасывается, и сразу открывается
нужный раздел.
"""

from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext

from keyboards.client import (
    BTN_BOOKING, BTN_PRICE, BTN_PORTFOLIO, BTN_REVIEWS,
    BTN_PROMOTIONS, BTN_FAQ, BTN_CONTACTS, BTN_SOCIAL,
)
from handlers.client_catalog import price_list_entry, portfolio_entry
from handlers.client_content import (
    booking_entry, promotions_entry, faq_entry,
    reviews_entry, contacts_entry, social_entry,
)

router = Router(name="menu_guard")

MENU_HANDLERS = {
    BTN_BOOKING: booking_entry,
    BTN_PRICE: price_list_entry,
    BTN_PORTFOLIO: portfolio_entry,
    BTN_REVIEWS: reviews_entry,
    BTN_PROMOTIONS: promotions_entry,
    BTN_FAQ: faq_entry,
    BTN_CONTACTS: contacts_entry,
    BTN_SOCIAL: social_entry,
}


@router.message(F.text.in_(MENU_HANDLERS.keys()))
async def any_menu_button_pressed(message: Message, state: FSMContext):
    # Сбрасываем любое незавершённое состояние (отзыв, рассылку,
    # редактирование чего-либо в админке и т.д.) - кнопка меню всегда
    # должна работать, а не "теряться" внутри незакрытого диалога.
    current_state = await state.get_state()
    if current_state is not None:
        await state.clear()

    handler = MENU_HANDLERS[message.text]
    await handler(message)
