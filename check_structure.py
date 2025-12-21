import sqlite3


def check_table_structure():
    # Подключение к базе данных
    # Убедитесь, что название файла правильное!
    conn = sqlite3.connect('chefbot.db')  # если файл называется иначе - измените!
    cursor = conn.cursor()

    print("=" * 60)
    print("АНАЛИЗ СТРУКТУРЫ БАЗЫ ДАННЫХ")
    print("=" * 60)

    # 1. Какие таблицы есть в базе?
    print("\n📋 ВСЕ ТАБЛИЦЫ В БАЗЕ ДАННЫХ:")
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()

    for table in tables:
        table_name = table[0]
        print(f"\n📊 ТАБЛИЦА: '{table_name}'")

        # 2. Какие колонки в этой таблице?
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()

        print("   КОЛОНКИ:")
        for col in columns:
            col_id, col_name, col_type, not_null, default_val, pk = col
            print(f"   - {col_name} (тип: {col_type})")

        # 3. Сколько записей в таблице?
        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        count = cursor.fetchone()[0]
        print(f"   Всего записей: {count}")

        # 4. Покажем первые 3 записи для понимания структуры
        if count > 0:
            print(f"   ПЕРВЫЕ 3 ЗАПИСИ:")
            cursor.execute(f"SELECT * FROM {table_name} LIMIT 3")
            records = cursor.fetchall()

            # Покажем названия колонок
            cursor.execute(f"PRAGMA table_info({table_name})")
            col_names = [col[1] for col in cursor.fetchall()]
            print(f"   Колонки: {', '.join(col_names)}")

            for i, record in enumerate(records, 1):
                print(f"   {i}. {record}")

    conn.close()
    print("\n" + "=" * 60)
    print("Скопируйте эту информацию и покажите мне!")
    print("=" * 60)
    input("\nНажмите Enter для выхода...")


if __name__ == "__main__":
    check_table_structure()