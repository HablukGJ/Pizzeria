from datetime import datetime
import sqlite3
import re

DATABASE_FILE = 'users_data.db'

# Создаем регулярные выражения
NAME_PATTERN = re.compile(r'^[А-ЯЁ][а-яё]+ [А-ЯЁ][а-яё]+ [А-ЯЁ][а-яё]+$')
EMAIL_PATTERN = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")
PHONE_PATTERN = re.compile(r"^(\+7|8)\s?\(?\d{3}\)?[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}$")
DATE_PATTERN = re.compile(r'\d\d/\d\d/\d{4}')

client_name = ''

order_data = {}

selected_ingredients = {}
ingredients_for_pizza = []

def init_db():
    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS checks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_name TEXT,
            ingredient TEXT,
            total INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def save_data(data):
    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO checks (client_name, ingredient, total) VALUES (?, ?, ?)
    """, (data['client_name'],
        data['ingredient'],
        data['total']))
    conn.commit()
    conn.close()

# Создаем словари с меню
menu_kids = {
    "Пицца KIDS 700г": 999,
    "Котлета куриная 300г": 299,
    "Картофельное пюре 250г": 299,
    "Куриный суп 300г": 399,
    "Пельмени 300г": 599,
    "Чизкейк 70г": 199,
    "Шоколадный фондан 70г": 249,
    "Кастомная пицца (максимум 5 ингредиентов)": 1099
}
bar_menu_kids = {
    "Яблочный сок 100г": 149,
    "Апельсиновый сок 100г": 199
}
menu_adult = {
    "Пицца Маргарет 1000г": 1299,
    "Котлета куриная 600г": 399,
    "Картофельное пюре 250г": 399,
    "Том ям 700г": 699,
    "Пельмени 300г": 599,
    "Чизкейк 70г": 199,
    "Шоколадный фондан 70г": 249,
    "Кастомная пицца (максимум 5 ингредиентов)": 1099
}
bar_menu_adult = {
    "Яблочный сок 100г": 149,
    "Апельсиновый сок 100г": 199
}
ingredients_for_pizza_menu = ["Колбаса", "Помидоры", "Сыр", "Огурцы", "Перец халапеньо", "Базилик", "Груша"]


def payment_process(is_birthday):
    while True:
        try:
            payment_method = int(input("Как вы хотите оплатить?\n"
                                       "1. Картой\n"
                                       "2. Наличными\n"))
            if payment_method == 1:
                try:
                    save_data(order_data)
                except Exception as e:
                    print(e)
                print("Прикладывайте!")
                break

            elif payment_method == 2:
                total = 0
                for i in selected_ingredients:
                    total += int(selected_ingredients[i])
                if is_birthday:
                    total *= 0.9
                while True:
                    amount = float(input("Какую сумму вы мне отдадите?"))
                    if amount < total:
                        print("Извините, этого не достаточно!")
                    else:
                        print(f"Спасибо за заказ! Вот ваша сдача: {amount - total}р.")
                        break
                try:
                    save_data(order_data)
                except Exception as e:
                    print(e)
                break
            else:
                print("Введите корректный вариант!")
                continue
        except:
            print("Пожалуйста, введите число!")


# Декоратор
def select(func):
    def output_func(age, is_birthday = False):
        print('-' * 100)
        func(age)
        print('-' * 100)
    return output_func

@select
def show_pizza_ingredients(age):
    for i in range(len(ingredients_for_pizza_menu)):
        print(f"{i + 1}. {ingredients_for_pizza_menu[i]}\n")

@select
def show_bar_menu(age):
    if age < 18:
        print("Тебе доступно барное детское меню:")
        j = 1
        for i in bar_menu_kids:
            print(f'{j}. {i}{" " * (100 - len(i) - len(str(bar_menu_kids[i])))}{bar_menu_kids[i]}')
            j += 1
    else:
        print("Тебе доступно барное меню для взрослых: ")
        j = 1
        for i in bar_menu_adult:
            print(f'{j}. {i}{" " * (100 - len(i) - len(str(bar_menu_adult[i])))}{bar_menu_adult[i]}')
            j += 1

@select
def show_menu(age):
    if age < 18:
        print("Тебе доступно детское меню:")
        j = 1
        for i in menu_kids:
            print(f'{j}. {i}{" " * (100 - len(i) - len(str(menu_kids[i])))}{menu_kids[i]}')
            j += 1

    else:
        print("Тебе доступно взрослое меню:")
        j = 1
        for i in menu_adult:
            print(f'{j}. {i}{" " * (100 - len(i) - len(str(menu_adult[i])))}{menu_adult[i]}')
            j += 1

@select
def show_total(is_birthday, age = 0):
    global order_data
    total = 0
    for i in selected_ingredients:
        total += int(selected_ingredients[i])
    if is_birthday:
        total *= 0.9

    print("ЧЕК: ")
    for i in selected_ingredients:
        print(f"{i}{' ' * (100 - len(i) - len(str(selected_ingredients[i])))}{selected_ingredients[i]}")
    order_data['total'] = total
    order_data['ingredient'] = ','.join(selected_ingredients)
    order_data['client_name'] = client_name
    print(f"ВСЕГО: {total} руб.")

def order_menu(age, is_birthday):
    init_db()
    print('Приветствуем вас в нашей пиццерии! Что пожелаете заказать?')
    while True:

        show_menu(age=age)

        while True:
            try:
                order = int(input("Введите номер заказа (0 для вывода чека): "))
                if order < 0 or order > 8:
                    print('Введите существующий номер')
                    continue
                elif order == 0:
                    show_total(is_birthday, age)
                    payment_process(is_birthday)
                    exit(0)
                elif order == 8:
                    show_pizza_ingredients(age=age)
                    while True:
                        try:
                            if len(ingredients_for_pizza) < 5:
                                _option = int(input("Введите номер ингредиента (0 чтобы закончить): "))
                                if not (-1 < _option < 8):
                                    print("Введите корректный номер!")
                                    continue
                                elif _option == 0:
                                    selected_ingredients[f"{list(menu_adult)[7]} ({', '.join(ingredients_for_pizza)})"] = menu_adult[list(menu_adult)[7]]
                                    break
                                elif ingredients_for_pizza_menu[int(_option) - 1] in ingredients_for_pizza:
                                    print("Данный ингредиент уже выбран!")
                                    continue
                                else:
                                    ingredients_for_pizza.append(ingredients_for_pizza_menu[int(_option) - 1])
                            else:
                                print("Максимальное кол-во ингредиентов набрано!")
                                selected_ingredients[f"{list(menu_adult)[7]} ({', '.join(ingredients_for_pizza)})"] = \
                                list(menu_adult)[7]
                                break
                        except Exception as e:
                            print(e)
                            continue
                    break
                else:
                    if age < 18:
                        selected_ingredients[list(menu_kids)[order - 1]] = menu_kids[list(menu_kids)[order - 1]]
                    else:
                        selected_ingredients[list(menu_adult)[order - 1]] = menu_adult[list(menu_adult)[order - 1]]
                    break
            except Exception as e:
                print(e)
                continue

        show_bar_menu(age=age)

        while True:
            try:
                order = int(input("Введите номер заказа (0 для вывода чека): "))
                if order < 0 or order > 2:
                    print('Введите существующий номер')
                    continue
                elif order == 0:
                    show_total(is_birthday, age)
                    payment_process(is_birthday)
                    exit(0)
                else:
                    if age < 18:
                        selected_ingredients[list(bar_menu_kids)[order - 1]] = bar_menu_kids[list(bar_menu_kids)[order - 1]]
                    else:
                        selected_ingredients[list(bar_menu_adult)[order - 1]] = bar_menu_adult[list(bar_menu_adult)[order - 1]]
                    break
            except Exception as e:
                print(e)
                continue

while True:
    name = input("Введите свое ФИО: ")
    if not NAME_PATTERN.match(name):
        print('Введите ФИО корректно')
        continue
    else:
        client_name = name
        break

while True:
    email = input("Введите почту: ")
    if not EMAIL_PATTERN.match(email):
        print('Введите почту корректно')
        continue
    else:
        break

while True:
    phone = input("Введите телефон: ")
    if not PHONE_PATTERN.match(phone):
        print('Введите телефон корректно')
        continue
    else:
        break

while True:
    date_of_birth = input("Введите датц рождения (ДД/ММ/ГГГГ): ")
    if not DATE_PATTERN.match(date_of_birth):
        print('Введите дату корректно')
        continue
    else:
        birthday_convert = lambda date: date.split('/')[0:2]
        nowday = str(datetime.now().date()).split('-')[1:3]
        nowday.reverse()
        is_birthday = True if birthday_convert(date_of_birth) == nowday else False
        try:
            datetime(int(date_of_birth.split('/')[2]), int(date_of_birth.split('/')[1]), int(date_of_birth.split('/')[0]))
        except:
            print("Введите существующую дату")
            continue
        age = datetime.now().year - int(date_of_birth.split('/')[2])
        if is_birthday:
            print("Вот это да, у вас день рождения! Наши поздравления, в честь праздника у вас скидка 10% на все блюда!")
        break

order_menu(age, is_birthday)