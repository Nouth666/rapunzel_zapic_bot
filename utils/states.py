# -*- coding: utf-8 -*-
"""Все состояния FSM (машины состояний) бота собраны здесь."""

from aiogram.fsm.state import State, StatesGroup


class CategoryForm(StatesGroup):
    name = State()


class ServiceForm(StatesGroup):
    category = State()
    name = State()
    description = State()
    price = State()


class ServiceEditField(StatesGroup):
    waiting_value = State()


class PromoForm(StatesGroup):
    title = State()
    text = State()
    photo = State()


class FaqForm(StatesGroup):
    question = State()
    answer = State()


class ReviewAdminForm(StatesGroup):
    author_name = State()
    text = State()
    photo = State()


class ClientReviewForm(StatesGroup):
    text = State()
    photo = State()


class BroadcastForm(StatesGroup):
    content = State()
    confirm = State()


class ScheduleForm(StatesGroup):
    working_hours = State()
    closed_note = State()
    booking_url = State()


class ContactsForm(StatesGroup):
    waiting_value = State()


class ClientPhoneForm(StatesGroup):
    phone = State()


class PortfolioForm(StatesGroup):
    photo = State()
    caption = State()
