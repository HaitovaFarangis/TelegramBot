import psycopg2
import asyncio
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup

bot = Bot(token='7286495207:AAHSrDKPH5ym416NF6hQgvX07t8CBH3FCVY')
dp = Dispatcher()

but1 = KeyboardButton(text='/Register')
but2 = KeyboardButton(text='/Login')

but12 = ReplyKeyboardMarkup(
    keyboard=[[but1, but2]],
    resize_keyboard=True
)

key1 = InlineKeyboardButton(text="By telegram info's", callback_data='by_teleg')
key2 = InlineKeyboardButton(text='By myself', callback_data='by_myself')

key12 = InlineKeyboardMarkup(
    inline_keyboard=[[key1, key2]],
)

but3 = KeyboardButton(text='/Show_all_products')
but4 = KeyboardButton(text='/See_my_cart')
but5 = KeyboardButton(text='/Logout')

but345 = ReplyKeyboardMarkup(
    keyboard=[[but3, but4], [but5]],
    resize_keyboard=True
)

but_admin_add = KeyboardButton(text='/Add_product')
but_admin_show = KeyboardButton(text='/Show_all_products')

but_admin = ReplyKeyboardMarkup(
    keyboard=[[but_admin_add, but_admin_show]],
    resize_keyboard=True
)

class Register(StatesGroup):
    username = State()
    password = State()
    created_at = State()


class Login(StatesGroup):
    username = State()
    password = State()


class Logout(StatesGroup):
    username = State()


class Cartss(StatesGroup):
    quantity = State()
    product_id = State()
    created_at = State()


class AdminAdd(StatesGroup):
    name = State()
    price = State()
    quantity = State()


class AdminUpdate(StatesGroup):
    name = State()
    price = State()
    quantity = State()
