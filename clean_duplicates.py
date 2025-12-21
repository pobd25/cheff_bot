import sqlite3


def clean_duplicates():
    # Подключение к вашей базе данных
    conn = sqlite3.connect('chefbot.db')  # замените на имя вашего файла БД
    cursor = conn.cursor()

    # 1. Посмотреть текущие дубликаты (для проверки)
    print("Поиск дубликатов...")
    cursor.execute("""
        SELECT title, COUNT(*) as count 
        FROM recipes 
        GROUP BY title 
        HAVING COUNT(*) > 1
    """)

    duplicates = cursor.fetchall()
    print(f"Найдено {len(duplicates)} рецептов с дубликатами:")
    for title, count in duplicates:
        print(f"  '{title}' - {count} копий")

    if input("\nПродолжить очистку? (y/n): ").lower() != 'y':
        print("Отмена операции")
        return

    # 2. Вариант A: Если есть поле id
    print("\nУдаление дубликатов...")
    cursor.execute("""
        DELETE FROM recipes 
        WHERE rowid NOT IN (
            SELECT MIN(rowid) 
            FROM recipes 
            GROUP BY title, ingredients
        )
    """)

    # Или Вариант B: По конкретным полям (подстройте под вашу структуру)
    """
    cursor.execute('''
        DELETE FROM recipes 
        WHERE rowid NOT IN (
            SELECT MIN(rowid) 
            FROM recipes 
            GROUP BY title, ingredients, instructions
        )
    ''')
    """

    # 3. Сохранить изменения
    conn.commit()

    # 4. Проверить результат
    cursor.execute("SELECT COUNT(*) FROM recipes")
    total = cursor.fetchone()[0]
    print(f"\nОсталось {total} уникальных рецептов")

    conn.close()
    print("Очистка завершена!")


if __name__ == "__main__":
    clean_duplicates()