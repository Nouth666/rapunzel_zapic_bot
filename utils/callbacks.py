# -*- coding: utf-8 -*-
"""Фабрики callback_data для инлайн-кнопок (aiogram 3)."""

from aiogram.filters.callback_data import CallbackData


# ---------- Клиентская часть ----------

class CategoryCB(CallbackData, prefix="cat"):
    id: int


class NavCB(CallbackData, prefix="nav"):
    to: str  # main_menu, price_list, portfolio, reviews, faq, promotions, contacts, social, booking


class ReviewAddCB(CallbackData, prefix="rev_add"):
    action: str  # start / skip_photo / send


class FaqItemCB(CallbackData, prefix="faq_item"):
    id: int


# ---------- Админ-часть ----------

class AdminMenuCB(CallbackData, prefix="admin"):
    section: str


class AdminCategoryCB(CallbackData, prefix="a_cat"):
    action: str  # list, view, add, delete
    id: int = 0


class AdminServiceCB(CallbackData, prefix="a_srv"):
    action: str  # view, add, edit_field, delete
    id: int = 0
    category_id: int = 0
    field: str = ""


class AdminReviewCB(CallbackData, prefix="a_rev"):
    action: str  # approve, delete
    id: int


class AdminPromoCB(CallbackData, prefix="a_promo"):
    action: str  # toggle, delete
    id: int


class AdminFaqCB(CallbackData, prefix="a_faq"):
    action: str  # delete
    id: int


class AdminScheduleCB(CallbackData, prefix="a_sched"):
    action: str  # working_hours, closed_note, booking_url


class AdminContactsCB(CallbackData, prefix="a_contacts"):
    field: str  # city, address, phone, telegram_url, vk_url, max_url, instagram_url


class AdminPortfolioCB(CallbackData, prefix="a_portf"):
    action: str  # add, delete, list
    id: int = 0


class AdminBroadcastCB(CallbackData, prefix="a_bcast"):
    action: str  # confirm, cancel


class ConfirmCB(CallbackData, prefix="confirm"):
    action: str
    id: int = 0
