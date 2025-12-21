Руководство разработчика
========================

.. contents:: Содержание

Введение
--------

Проект "Шеф-бот для Telegram" - учебный проект на Python.

Структура проекта
-----------------

::

    pythonProject3/
    ├── bot_front.py              # Telegram бот (основной файл)
    ├── bot_back.py               # Логика поиска и история
    ├── recep.py                  # Работа с рецептами
    ├── db.py                     # База данных SQLite
    ├── config.py                 # Конфигурация
    ├── check_structure.py        # Проверка структуры БД
    ├── clean_duplicates.py       # Очистка дубликатов
    ├── clean_all_duplicates.py   # Полная очистка дубликатов
    ├── clean_fixed.py            # Исправленная очистка
    ├── remove_duplicates.py      # Удаление дубликатов
    ├── imghdr_fix.py             # Исправление для изображений
    ├── novayabd.py               # (Пустой файл)
    ├── rescopbd.py               # Копирование БД
    └── requirements.txt          # Зависимости

Архитектура
-----------

**Frontend (Telegram интерфейс):**
- ``bot_front.py`` - обработка команд Telegram
- Команды: ``/start``, ``/help``, ``/menu``, ``/history``
- Использует библиотеку ``python-telegram-bot``

**Backend (Логика):**
- ``bot_back.py`` - класс ``SearchHistory``, функции поиска
- ``recep.py`` - работа с рецептами

**База данных:**
- ``db.py`` - инициализация SQLite базы
- Таблицы: ``recipes``, ``ingredients``, ``recipe_ingredients``

**Утилиты:**
- Скрипты очистки (``clean_*.py``)
- Проверка структуры (``check_structure.py``)
- Копирование БД (``rescopbd.py``)

Детали реализации
-----------------

bot_front.py
~~~~~~~~~~~~

**Основные обработчики команд:**

.. code-block:: python

    # Регистрация обработчиков команд
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_menu))
    app.add_handler(CommandHandler("menu", show_new_search_menu))
    app.add_handler(CommandHandler("history", show_search_history))

**Конфигурация бота:**
Токен бота задаётся в файле ``config.py``:

.. code-block:: python

    import os
    TOKEN = os.environ.get('TOKEN', '8445860483:AAHiZC3gIQfqCNckmWd369AoCOfkpPzaGSg')

bot_back.py
~~~~~~~~~~~

**Класс SearchHistory:**

Класс для управления историей поиска пользователей:

.. code-block:: python

    class SearchHistory:
        def __init__(self, user_id):
            self.user_id = user_id
            self.history = self._load_history()
        
        def _load_history(self):
            # Загрузка истории из JSON файла
            # При ошибках возвращает пустой список
        
        def _save_history(self):
            # Сохранение истории в JSON файл
            # Сохраняет только последние 10 записей
        
        def add_search(self, ingredients, recipes_found):
            # Добавление нового поиска в историю
            # Сохраняет: timestamp, ингредиенты, количество найденных рецептов
            # Ограничивает историю 10 последними записями
        
        def get_history(self):
            # Получение истории поиска в обратном порядке (последние первые)

**Функции поиска:**

.. code-block:: python

    def search_in_database(ingredients):
        # Поиск рецептов в базе данных по списку ингредиентов
        # Использует SQLite подключение
        # Возвращает идентификаторы найденных рецептов
    
    def get_recipe_from_db(recipe_id):
        # Получение полной информации о рецепте по ID
        # Подключается к базе данных SQLite
    
    def get_similar_recipes(found_ingredients):
        # Поиск похожих рецептов
        # Использует расширенный поиск по ингредиентам

**Файлы данных:**
- ``HISTORY_FILE`` - JSON файл для хранения истории поиска
- ``DB_FILE`` - SQLite база данных (``chefbot.db``)

Алгоритмы работы
~~~~~~~~~~~~~~~~

**Алгоритм 1: Поиск рецептов**

1. Пользователь отправляет команду ``/menu``
2. Бот запрашивает ингредиенты для поиска
3. Вызывается функция ``search_in_database(ingredients)``
4. Результаты передаются в ``SearchHistory.add_search()``
5. История сохраняется в JSON файл

**Алгоритм 2: Управление историей поиска**

1. При создании объекта ``SearchHistory(user_id)`` загружается история из JSON
2. Каждый новый поиск добавляется через ``add_search()``
3. История ограничивается 10 последними записями
4. При запросе ``/history`` возвращаются записи в обратном порядке

**Алгоритм 3: Работа с базой данных**

1. Подключение к SQLite: ``sqlite3.connect(DB_FILE)``
2. Выполнение SQL-запросов через cursor
3. Закрытие соединения после выполнения операций

Установка и запуск
------------------

1. **Установка зависимостей:**

   .. code-block:: bash

       pip install python-telegram-bot

2. **Настройка конфигурации:**
   - Отредактируйте ``config.py``
   - Укажите токен бота

3. **Инициализация БД:**

   .. code-block:: bash

       python db.py

4. **Запуск бота:**

   .. code-block:: bash

       python bot_front.py

Работа с базой данных
---------------------

**Основные операции:**

1. Подключение:

   .. code-block:: python

       import sqlite3
       conn = sqlite3.connect('chefbot.db')
       cursor = conn.cursor()

2. Выполнение запросов:

   .. code-block:: python

       cursor.execute("SELECT * FROM recipes WHERE ...")
       results = cursor.fetchall()

3. Сохранение изменений:

   .. code-block:: python

       conn.commit()
       conn.close()

Скрипты обслуживания
--------------------

1. **Очистка дубликатов:**
   
   .. code-block:: bash

       # Разные варианты очистки
       python clean_duplicates.py
       python clean_all_duplicates.py
       python clean_fixed.py
       python remove_duplicates.py

2. **Проверка структуры:**

   .. code-block:: bash

       python check_structure.py

3. **Резервное копирование:**

   .. code-block:: bash

       python rescopbd.py

4. **Исправление изображений:**
   - Модуль ``imghdr_fix.py``

Тестирование
------------

**Ручное тестирование:**

1. Запустите бота: ``python bot_front.py``
2. В Telegram протестируйте команды:
   - ``/start`` - приветствие
   - ``/help`` - справка
   - ``/menu`` - меню поиска
   - ``/history`` - история

3. Проверьте работу поиска
4. Проверьте сохранение истории

Логирование
-----------

Проект использует стандартное логирование Python:

.. code-block:: python

    import logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

Известные проблемы
------------------

1. **Пустой файл:** ``novayabd.py``
2. **Дублирование кода:** Несколько скриптов очистки с похожей функциональностью
3. **Минимальная обработка ошибок:** Требуется улучшение обработки исключений
4. **Отсутствие тестов:** Нет автоматических тестов

Дальнейшее развитие
-------------------

**Возможные улучшения:**

1. Добавление новых команд поиска
2. Улучшение интерфейса (больше inline-кнопок)
3. Добавление миграций базы данных
4. Создание unit-тестов
5. Рефакторинг дублирующегося кода
6. Добавление веб-интерфейса для администрирования

Версионирование
---------------

Проект использует Git для контроля версий:

.. code-block:: bash

    git add .
    git commit -m "Описание изменений"
    git push origin main

Лицензия
--------

Учебный проект. Может использоваться для обучения и модификации.

