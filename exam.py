import psycopg2
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram import types, F
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from states1 import dp, bot, but12, key12, but345, Register, Login, Logout, Cartss, but_admin, AdminAdd, AdminUpdate
from classes1 import User, Products, Carts

session = {}

conn = psycopg2.connect(
    host="localhost",
    database="Doctor",
    port=5432,
    user="postgres",
    password="Fara2010*"
)
cursor = conn.cursor()

cursor.execute('''
create table if not exists users (
id serial primary key,
telegram_id varchar(100) unique,
username varchar(50) unique,
password varchar(50),
is_admin boolean default false,
created_at date
);
''')

cursor.execute('''
create table if not exists products (
id serial primary key,
name varchar(50) not null,
description text,
price real not null,
quantity int default 0,
image varchar(255),
created_at date
);
''')

cursor.execute('''
create table if not exists carts(
id serial primary key,
user_id int references users(id),
product_id int references products(id),
quantity int not null,
created_at date
);
''')

cursor.execute('''
create table if not exists orders(
id serial primary key,
user_id int references users(id),
cart_id int references carts(id),
total_price int,
status varchar(50),
created_at date
);
''')

conn.commit()


@dp.message(Command('start'))
async def start(message: types.Message):
    if User.get_id(message.from_user.id) is None:
        await message.answer('Lets begin, use keyboard', reply_markup=but12)
    else:
        await message.answer('Lets begin /Login')


@dp.message(Command('Register'))
async def register(message: types.Message, state: FSMContext):
    await message.answer(
        '''Do you want to register 
with 
🔹telegram info's 
or
🔹by yourself''', reply_markup=key12
    )


@dp.callback_query(F.data == 'by_myself')
async def wait_name(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    await callback.message.answer("Enter a username ")
    await state.set_state(Register.username)


@dp.message(Register.username)
async def get_name(message: types.Message, state: FSMContext):
    await state.update_data(username=message.text)
    await message.answer("Enter a password")
    await state.set_state(Register.password)


@dp.message(Register.password)
async def get_pass(message: types.Message, state: FSMContext):
    await state.update_data(password=message.text)
    await message.answer("Enter today's date (YYYY-MM-DD)")
    await state.set_state(Register.created_at)


@dp.message(Register.created_at)
async def get_created_at(message: types.Message, state: FSMContext):
    await state.update_data(created_at=message.text)
    data = await state.get_data()
    new_user = User(data['username'], data['password'], data['created_at'])
    user_id = message.from_user.id
    new_user.save(user_id)
    await message.answer('You registered! /Login')
    print(f"{data['username']} ---> {data['password']} ---> {user_id}")
    await state.clear()


@dp.message(Command('Login'))
async def login(message: types.Message, state: FSMContext):
    await message.answer("Ok let's start\nEnter your username")
    await state.set_state(Login.username)


@dp.message(Login.username)
async def get_login_name(message: types.Message, state: FSMContext):
    await state.update_data(username=message.text)
    await message.answer("Enter your password")
    await state.set_state(Login.password)


@dp.message(Login.password)
async def get_login_pass(message: types.Message, state: FSMContext):
    await state.update_data(password=message.text)
    d1 = await state.get_data()
    user_record = User.get_all(d1['username'], d1['password'])
    if user_record is not None:
        user_id = message.from_user.id
        session[f'{message.from_user.id}'] = user_id
        session[f'{message.from_user.id}_id'] = user_record[0]
        await message.answer('You logged in!', reply_markup=but345)
    else:
        await message.answer("You couldn't login")
    await state.clear()


@dp.message(Command('Logout'))
async def logout(message: types.Message, state: FSMContext):
    await message.answer("Enter your username")
    await state.set_state(Logout.username)


@dp.message(Logout.username)
async def logout_name(message: types.Message, state: FSMContext):
    await state.update_data(username=message.text)
    if User.get_id(message.from_user.id) is None:
        await message.answer("You even didn't login")
    else:
        global session
        session.pop(f'{message.from_user.id}', None)
        session.pop(f'{message.from_user.id}_id', None)
        await message.answer('Done! You logout')
    await state.clear()



@dp.message(Command('Show_all_products'))
async def show_products(message: types.Message):
    user_id = session.get(f'{message.from_user.id}_id')
    if not user_id:
        await message.answer("You are not logged in. Please /Login first.")
        return
    for i in Products.get_all():
        key3 = InlineKeyboardButton(text='Add_to_my_products', callback_data=f'add_{i[0]}')
        key_add = InlineKeyboardMarkup(inline_keyboard=[[key3]])
        await message.answer(f"""
📦 Product Info
➖➖➖➖➖➖➖➖
🆔 ID: {i[0]}
🏷️ Name: {i[1]}
📝 Description: {i[2]}
💰 Price: {i[3]} $
📦 Quantity: {i[4]}
📅 Created: {i[6]}
➖➖➖➖➖➖➖➖
""", reply_markup=key_add)


@dp.callback_query(F.data.startswith('add_'))
async def add_product(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    product_id = callback.data.split('_')[1]
    await state.update_data(product_id=product_id)
    await callback.message.answer(f'How many of product with ID: {product_id} do you want? (Quantity)')
    await state.set_state(Cartss.quantity)


@dp.message(Cartss.quantity)
async def get_quantity(message: types.Message, state: FSMContext):
    await state.update_data(quantity=message.text)
    await message.answer('When was this product created?')
    await state.set_state(Cartss.created_at)


@dp.message(Cartss.created_at)
async def get_created(message: types.Message, state: FSMContext):
    await state.update_data(created_at=message.text)
    user_id = session[f'{message.from_user.id}_id']
    data = await state.get_data()
    try:
        Carts.insert(user_id, data['product_id'], data['quantity'], data['created_at'])
        await message.answer("Done")
    except:
        await message.answer("Error, Couldn't add a product")

@dp.message(Command('See_my_cart'))
async def see_my_cart(message: types.Message):
    user_id = session.get(f'{message.from_user.id}_id')
    if not user_id:
        await message.answer("You are not logged in. Please /Login first.")
        return

    cart_items = Carts.get_all()
    for item in cart_items:
        if item[1] == user_id: 
            product_name = Products.get_name(item[2]) 
            key_delete = InlineKeyboardMarkup(
                inline_keyboard=[[InlineKeyboardButton(text='Delete', callback_data=f'delete_{item[2]}')]]
            )
            await message.answer(f"""
👤 User ID: {item[1]}
📦 Product: {product_name} (ID: {item[2]})
🔢 Quantity: {item[3]}
📅 Created: {item[4]}
""", reply_markup=key_delete)


@dp.callback_query(F.data.startswith('delete_'))
async def delete_from_cart(callback: types.CallbackQuery):
    user_id = session.get(f'{callback.from_user.id}_id')
    if not user_id:
        await callback.answer("You are not logged in.")
        return
    product_id = callback.data.split('_')[1]
    try:
        Carts.delete(user_id, product_id)
        await callback.message.answer(f"Product ID {product_id} has been removed from your cart.")
    except:
        await callback.message.answer("Error: Could not delete this product.")
    await callback.answer()



@dp.message(Command('Add_product'))
async def add_product_admin(message: types.Message, state: FSMContext):
    await message.answer("Enter product name:")
    await state.set_state(AdminAdd.name)


@dp.message(AdminAdd.name)
async def get_product_name(message: types.Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("Enter price:")
    await state.set_state(AdminAdd.price)


@dp.message(AdminAdd.price)
async def get_product_price(message: types.Message, state: FSMContext):
    await state.update_data(price=message.text)
    await message.answer("Enter quantity:")
    await state.set_state(AdminAdd.quantity)


@dp.message(AdminAdd.quantity)
async def get_product_quantity(message: types.Message, state: FSMContext):
    await state.update_data(quantity=message.text)
    data = await state.get_data()
    Products.insert(data['name'], data['price'], data['quantity'])
    await message.answer(f"Product {data['name']} added!")
    await state.clear()


@dp.message(Command('Show_all_products'))
async def show_all_products_admin(message: types.Message):
    for i in Products.get_all():
        key_inline = InlineKeyboardMarkup(
            inline_keyboard=[[InlineKeyboardButton(text='Update', callback_data=f'update_{i[0]}'),
                              InlineKeyboardButton(text='Delete', callback_data=f'delete_{i[0]}')]]
        )
        await message.answer(f"""
🆔 ID: {i[0]}
🏷️ Name: {i[1]}
💰 Price: {i[2]}
📦 Quantity: {i[3]}
""", reply_markup=key_inline)


@dp.callback_query(F.data.startswith('delete_'))
async def admin_delete_product(callback: types.CallbackQuery):
    product_id = callback.data.split('_')[1]
    try:
        Products.delete(product_id)
        await callback.message.answer(f"Product ID {product_id} deleted!")
    except:
        await callback.message.answer("Error: Could not delete product.")
    await callback.answer()


@dp.callback_query(F.data.startswith('update_'))
async def admin_update_product(callback: types.CallbackQuery, state: FSMContext):
    product_id = callback.data.split('_')[1]
    await state.update_data(product_id=product_id)
    await callback.message.answer("Enter new product name:")
    await state.set_state(AdminUpdate.name)
    await callback.answer()


@dp.message(AdminUpdate.name)
async def update_name(message: types.Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("Enter new price:")
    await state.set_state(AdminUpdate.price)


@dp.message(AdminUpdate.price)
async def update_price(message: types.Message, state: FSMContext):
    await state.update_data(price=message.text)
    await message.answer("Enter new quantity:")
    await state.set_state(AdminUpdate.quantity)


@dp.message(AdminUpdate.quantity)
async def update_quantity(message: types.Message, state: FSMContext):
    data = await state.get_data()
    # Используем update2 для второго апдейта
    Products.update2(data['name'], data['price'], data['quantity'], data['product_id'])
    await message.answer(f"Product ID {data['product_id']} updated!")
    await state.clear()


if __name__ == '__main__':
    dp.run_polling(bot)
