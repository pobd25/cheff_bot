import sqlite3


def clean_all_duplicates_fixed():
    # Подключаемся к базе данных
    conn = sqlite3.connect('chefbot.db')
    cursor = conn.cursor()

    print("=" * 70)
    print("ОЧИСТКА ДУБЛИКАТОВ (ИСПРАВЛЕННАЯ ВЕРСИЯ)")
    print("=" * 70)

    # Сохраним исходные количества
    cursor.execute("SELECT COUNT(*) FROM recipes")
    original_recipes = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM ingredients")
    original_ingredients = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM recipe_ingredients")
    original_links = cursor.fetchone()[0]

    print(f"\n📊 ИСХОДНЫЕ ДАННЫЕ:")
    print(f"   Рецептов: {original_recipes}")
    print(f"   Ингредиентов: {original_ingredients}")
    print(f"   Связей рецепт-ингредиент: {original_links}")

    # Проверим, есть ли UNIQUE constraint
    print("\n🔍 Проверяю ограничения базы данных...")
    cursor.execute("PRAGMA foreign_key_list(recipe_ingredients)")
    foreign_keys = cursor.fetchall()

    cursor.execute("PRAGMA index_list(recipe_ingredients)")
    indexes = cursor.fetchall()

    print("   Ограничения в recipe_ingredients:")
    for idx in indexes:
        idx_name = idx[1]
        cursor.execute(f"PRAGMA index_info({idx_name})")
        idx_info = cursor.fetchall()
        if idx_info:
            columns = [info[2] for info in idx_info]
            print(f"   - Индекс '{idx_name}': {columns}")

    # ШАГ 1: Найдем дубликаты рецептов
    print("\n" + "=" * 70)
    print("ШАГ 1: Анализ дубликатов РЕЦЕПТОВ")
    print("=" * 70)

    cursor.execute("""
        SELECT title, COUNT(*) as copies, 
               GROUP_CONCAT(id) as ids
        FROM recipes 
        GROUP BY title 
        HAVING copies > 1
        ORDER BY copies DESC
    """)

    recipe_duplicates = cursor.fetchall()

    if recipe_duplicates:
        print(f"⚠️  Найдено {len(recipe_duplicates)} рецептов с дубликатами:\n")
        for title, count, ids in recipe_duplicates[:10]:  # покажем первые 10
            id_list = ids.split(',')
            keep_id = min(id_list)  # самый старый ID оставляем
            delete_ids = [i for i in id_list if i != keep_id]
            print(f"  '{title}' — {count} копий")
            print(f"     Оставляем ID: {keep_id}, удаляем: {', '.join(delete_ids)}")
    else:
        print("✅ Дубликатов рецептов не найдено")

    # ШАГ 2: Найдем дубликаты ингредиентов
    print("\n" + "=" * 70)
    print("ШАГ 2: Анализ дубликатов ИНГРЕДИЕНТОВ")
    print("=" * 70)

    cursor.execute("""
        SELECT name, COUNT(*) as copies, 
               GROUP_CONCAT(id) as ids
        FROM ingredients 
        GROUP BY name 
        HAVING copies > 1
        ORDER BY copies DESC
    """)

    ingredient_duplicates = cursor.fetchall()

    if ingredient_duplicates:
        print(f"⚠️  Найдено {len(ingredient_duplicates)} ингредиентов с дубликатами:\n")
        for name, count, ids in ingredient_duplicates[:10]:
            id_list = ids.split(',')
            keep_id = min(id_list)
            delete_ids = [i for i in id_list if i != keep_id]
            print(f"  '{name}' — {count} копий")
            print(f"     Оставляем ID: {keep_id}, удаляем: {', '.join(delete_ids)}")
        if len(ingredient_duplicates) > 10:
            print(f"  ... и еще {len(ingredient_duplicates) - 10} других")
    else:
        print("✅ Дубликатов ингредиентов не найдено")

    # ШАГ 3: Проверка на дубли связей
    print("\n" + "=" * 70)
    print("ШАГ 3: Проверка связей рецепт-ингредиент")
    print("=" * 70)

    cursor.execute("""
        SELECT recipe_id, ingredient_id, COUNT(*) as copies
        FROM recipe_ingredients 
        GROUP BY recipe_id, ingredient_id 
        HAVING copies > 1
        ORDER BY copies DESC
    """)

    link_duplicates = cursor.fetchall()

    if link_duplicates:
        print(f"⚠️  Найдено {len(link_duplicates)} дублированных связей")
    else:
        print("✅ Дубликатов связей не найдено")

    # ШАГ 4: Подтверждение
    print("\n" + "=" * 70)
    if not recipe_duplicates and not ingredient_duplicates:
        print("✅ Дубликатов не найдено, очистка не требуется")
        conn.close()
        return

    print("ВНИМАНИЕ: Будут удалены ВСЕ дубликаты во всех таблицах!")
    answer = input("\nПРОДОЛЖИТЬ очистку? (y/n): ").lower()

    if answer != 'y':
        print("❌ Операция отменена пользователем")
        conn.close()
        return

    print("\n🔄 Начинаю очистку...")

    # ШАГ 5: Удаляем дубликаты связей СНАЧАЛА (важно!)
    if link_duplicates:
        print("\n🗑️  Удаляю дубликаты связей рецепт-ингредиент...")

        # Временная таблица без дубликатов
        cursor.execute("""
            CREATE TEMP TABLE temp_links AS
            SELECT DISTINCT recipe_id, ingredient_id, quantity
            FROM recipe_ingredients
        """)

        # Удаляем старую таблицу и заменяем
        cursor.execute("DELETE FROM recipe_ingredients")
        cursor.execute("""
            INSERT INTO recipe_ingredients (recipe_id, ingredient_id, quantity)
            SELECT recipe_id, ingredient_id, quantity FROM temp_links
        """)

        cursor.execute("DROP TABLE temp_links")

        print(f"   Удалено дубликатов связей: {len(link_duplicates)}")

    # ШАГ 6: Обрабатываем дубликаты ИНГРЕДИЕНТОВ
    if ingredient_duplicates:
        print("\n🗑️  Обрабатываю дубликаты ингредиентов...")

        # Для каждого дубликата ингредиента
        for name, count, ids in ingredient_duplicates:
            id_list = [int(i) for i in ids.split(',')]
            keep_id = min(id_list)  # оставляем самый старый ID
            delete_ids = [i for i in id_list if i != keep_id]

            # Для каждого удаляемого ID ингредиента
            for old_id in delete_ids:
                # Находим все связи, где используется старый ID
                cursor.execute("""
                    SELECT recipe_id, quantity 
                    FROM recipe_ingredients 
                    WHERE ingredient_id = ?
                """, (old_id,))

                links_to_update = cursor.fetchall()

                # Обновляем связи на новый ID
                for recipe_id, quantity in links_to_update:
                    # Проверяем, нет ли уже такой связи с новым ID
                    cursor.execute("""
                        SELECT 1 FROM recipe_ingredients 
                        WHERE recipe_id = ? AND ingredient_id = ?
                    """, (recipe_id, keep_id))

                    if cursor.fetchone():
                        # Связь уже есть, удаляем старую
                        cursor.execute("""
                            DELETE FROM recipe_ingredients 
                            WHERE recipe_id = ? AND ingredient_id = ?
                        """, (recipe_id, old_id))
                    else:
                        # Связи нет, обновляем ID
                        cursor.execute("""
                            UPDATE recipe_ingredients 
                            SET ingredient_id = ? 
                            WHERE recipe_id = ? AND ingredient_id = ?
                        """, (keep_id, recipe_id, old_id))

                # Удаляем дубликат ингредиента
                cursor.execute("DELETE FROM ingredients WHERE id = ?", (old_id,))

        print(f"   Обработано дубликатов ингредиентов: {len(ingredient_duplicates)}")

    # ШАГ 7: Обрабатываем дубликаты РЕЦЕПТОВ
    if recipe_duplicates:
        print("\n🗑️  Обрабатываю дубликаты рецептов...")

        # Для каждого дубликата рецепта
        for title, count, ids in recipe_duplicates:
            id_list = [int(i) for i in ids.split(',')]
            keep_id = min(id_list)  # оставляем самый старый ID
            delete_ids = [i for i in id_list if i != keep_id]

            # Для каждого удаляемого ID рецепта
            for old_id in delete_ids:
                # Находим все связи, где используется старый ID рецепта
                cursor.execute("""
                    SELECT ingredient_id, quantity 
                    FROM recipe_ingredients 
                    WHERE recipe_id = ?
                """, (old_id,))

                links_to_update = cursor.fetchall()

                # Обновляем связи на новый ID
                for ingredient_id, quantity in links_to_update:
                    # Проверяем, нет ли уже такой связи с новым ID
                    cursor.execute("""
                        SELECT 1 FROM recipe_ingredients 
                        WHERE recipe_id = ? AND ingredient_id = ?
                    """, (keep_id, ingredient_id))

                    if cursor.fetchone():
                        # Связь уже есть, удаляем старую
                        cursor.execute("""
                            DELETE FROM recipe_ingredients 
                            WHERE recipe_id = ? AND ingredient_id = ?
                        """, (old_id, ingredient_id))
                    else:
                        # Связи нет, обновляем ID
                        cursor.execute("""
                            UPDATE recipe_ingredients 
                            SET recipe_id = ? 
                            WHERE recipe_id = ? AND ingredient_id = ?
                        """, (keep_id, old_id, ingredient_id))

                # Удаляем дубликат рецепта
                cursor.execute("DELETE FROM recipes WHERE id = ?", (old_id,))

        print(f"   Обработано дубликатов рецептов: {len(recipe_duplicates)}")

    # ШАГ 8: Обновляем счетчики
    print("\n🔧 Обновляю служебные счетчики...")

    cursor.execute("SELECT MAX(id) FROM recipes")
    max_recipe_id = cursor.fetchone()[0] or 0

    cursor.execute("SELECT MAX(id) FROM ingredients")
    max_ingredient_id = cursor.fetchone()[0] or 0

    cursor.execute("""
        UPDATE sqlite_sequence 
        SET seq = ? 
        WHERE name = 'recipes'
    """, (max_recipe_id,))

    cursor.execute("""
        UPDATE sqlite_sequence 
        SET seq = ? 
        WHERE name = 'ingredients'
    """, (max_ingredient_id,))

    # Сохраняем изменения
    conn.commit()

    # ШАГ 9: Финальный отчет
    print("\n" + "=" * 70)
    print("✅ ОЧИСТКА ЗАВЕРШЕНА!")
    print("=" * 70)

    # Новые количества
    cursor.execute("SELECT COUNT(*) FROM recipes")
    new_recipes = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM ingredients")
    new_ingredients = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM recipe_ingredients")
    new_links = cursor.fetchone()[0]

    print(f"\n📊 РЕЗУЛЬТАТ:")
    print(f"   Рецептов: было {original_recipes}, стало {new_recipes}")
    print(f"   Удалено: {original_recipes - new_recipes}")

    print(f"\n   Ингредиентов: было {original_ingredients}, стало {new_ingredients}")
    print(f"   Удалено: {original_ingredients - new_ingredients}")

    print(f"\n   Связей: было {original_links}, стало {new_links}")
    print(f"   Удалено: {original_links - new_links}")

    # Проверяем, остались ли дубликаты
    print("\n🔍 Проверяю, не осталось ли дубликатов...")

    cursor.execute("SELECT COUNT(DISTINCT title) FROM recipes")
    unique_recipes = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(DISTINCT name) FROM ingredients")
    unique_ingredients = cursor.fetchone()[0]

    if unique_recipes == new_recipes:
        print("✅ Рецепты: все уникальны")
    else:
        print(f"⚠️  Рецепты: есть дубликаты ({new_recipes} записей, {unique_recipes} уникальных)")

    if unique_ingredients == new_ingredients:
        print("✅ Ингредиенты: все уникальны")
    else:
        print(f"⚠️  Ингредиенты: есть дубликаты ({new_ingredients} записей, {unique_ingredients} уникальных)")

    conn.close()

    print("\n" + "=" * 70)
    print("💡 Чтобы проблема не повторилась, добавьте в скрипт заполнения:")
    print("""
# При добавлении рецепта:
cursor.execute("SELECT id FROM recipes WHERE title = ?", (название,))
if cursor.fetchone():
    print(f"Рецепт уже существует, пропускаю")
    continue

# При добавлении ингредиента:
cursor.execute("SELECT id FROM ingredients WHERE name = ?", (название,))
result = cursor.fetchone()
if result:
    ingredient_id = result[0]  # используем существующий ID
else:
    cursor.execute("INSERT INTO ingredients (name) VALUES (?)", (название,))
    ingredient_id = cursor.lastrowid
    """)
    print("=" * 70)
    input("\nНажмите Enter для выхода...")


if __name__ == "__main__":
    clean_all_duplicates_fixed()