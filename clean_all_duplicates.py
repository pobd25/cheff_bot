import sqlite3


def clean_all_duplicates():
    # Подключаемся к базе данных
    # Убедитесь, что файл называется recipes.db (или измените)
    conn = sqlite3.connect('chefbot.db')
    cursor = conn.cursor()

    print("=" * 70)
    print("ОЧИСТКА ВСЕХ ДУБЛИКАТОВ В БАЗЕ РЕЦЕПТОВ")
    print("=" * 70)

    # Сохраним исходные количества для отчета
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

    # ШАГ 1: Найдем дубликаты рецептов
    print("\n" + "=" * 70)
    print("ШАГ 1: Поиск дубликатов РЕЦЕПТОВ")
    print("=" * 70)

    cursor.execute("""
        SELECT title, COUNT(*) as copies 
        FROM recipes 
        GROUP BY title 
        HAVING copies > 1
        ORDER BY copies DESC
    """)

    recipe_duplicates = cursor.fetchall()

    if recipe_duplicates:
        print(f"⚠️  Найдено {len(recipe_duplicates)} рецептов с дубликатами:\n")
        for title, count in recipe_duplicates:
            print(f"  '{title}' — {count} копий")
    else:
        print("✅ Дубликатов рецептов не найдено")

    # ШАГ 2: Найдем дубликаты ингредиентов
    print("\n" + "=" * 70)
    print("ШАГ 2: Поиск дубликатов ИНГРЕДИЕНТОВ")
    print("=" * 70)

    cursor.execute("""
        SELECT name, COUNT(*) as copies 
        FROM ingredients 
        GROUP BY name 
        HAVING copies > 1
        ORDER BY copies DESC
    """)

    ingredient_duplicates = cursor.fetchall()

    if ingredient_duplicates:
        print(f"⚠️  Найдено {len(ingredient_duplicates)} ингредиентов с дубликатами:\n")
        for name, count in ingredient_duplicates[:15]:  # покажем первые 15
            print(f"  '{name}' — {count} копий")
        if len(ingredient_duplicates) > 15:
            print(f"  ... и еще {len(ingredient_duplicates) - 15} других")
    else:
        print("✅ Дубликатов ингредиентов не найдено")

    # ШАГ 3: Спросим подтверждение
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

    # ШАГ 4: Очищаем дубликаты ИНГРЕДИЕНТОВ (сначала их!)
    if ingredient_duplicates:
        print("\n🗑️  Удаляю дубликаты ингредиентов...")

        # Создаем таблицу для правильных соответствий старых ID -> новых ID
        cursor.execute("""
            CREATE TEMP TABLE ingredient_mapping AS
            SELECT old_id, new_id FROM (
                SELECT 
                    i.id as old_id,
                    (SELECT MIN(id) FROM ingredients i2 WHERE i2.name = i.name) as new_id
                FROM ingredients i
            ) WHERE old_id != new_id
        """)

        # Обновляем recipe_ingredients: заменяем старые ID ингредиентов на новые
        cursor.execute("""
            UPDATE recipe_ingredients
            SET ingredient_id = (
                SELECT new_id FROM ingredient_mapping m 
                WHERE m.old_id = recipe_ingredients.ingredient_id
            )
            WHERE ingredient_id IN (SELECT old_id FROM ingredient_mapping)
        """)

        # Удаляем дубликаты ингредиентов
        cursor.execute("""
            DELETE FROM ingredients 
            WHERE id NOT IN (
                SELECT MIN(id) 
                FROM ingredients 
                GROUP BY name
            )
        """)

        print(f"   Удалено дубликатов ингредиентов: {len(ingredient_duplicates)}")

    # ШАГ 5: Очищаем дубликаты РЕЦЕПТОВ
    if recipe_duplicates:
        print("\n🗑️  Удаляю дубликаты рецептов...")

        # Создаем таблицу для соответствий ID рецептов
        cursor.execute("""
            CREATE TEMP TABLE recipe_mapping AS
            SELECT old_id, new_id FROM (
                SELECT 
                    r.id as old_id,
                    (SELECT MIN(id) FROM recipes r2 WHERE r2.title = r.title) as new_id
                FROM recipes r
            ) WHERE old_id != new_id
        """)

        # Обновляем recipe_ingredients: заменяем старые ID рецептов на новые
        cursor.execute("""
            UPDATE recipe_ingredients
            SET recipe_id = (
                SELECT new_id FROM recipe_mapping m 
                WHERE m.old_id = recipe_ingredients.recipe_id
            )
            WHERE recipe_id IN (SELECT old_id FROM recipe_mapping)
        """)

        # Удаляем дубликаты рецептов
        cursor.execute("""
            DELETE FROM recipes 
            WHERE id NOT IN (
                SELECT MIN(id) 
                FROM recipes 
                GROUP BY title
            )
        """)

        print(f"   Удалено дубликатов рецептов: {len(recipe_duplicates)}")

    # ШАГ 6: Удаляем дубликаты связей (если остались)
    print("\n🗑️  Удаляю дубликаты связей рецепт-ингредиент...")
    cursor.execute("""
        DELETE FROM recipe_ingredients 
        WHERE rowid NOT IN (
            SELECT MIN(rowid) 
            FROM recipe_ingredients 
            GROUP BY recipe_id, ingredient_id
        )
    """)

    deleted_links = cursor.rowcount
    if deleted_links > 0:
        print(f"   Удалено дубликатов связей: {deleted_links}")

    # ШАГ 7: Обновляем счетчики в sqlite_sequence
    print("\n🔧 Обновляю служебные счетчики...")

    # Для таблицы recipes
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

    # ШАГ 8: Показываем результат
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
    print(f"   Удалено дубликатов: {original_recipes - new_recipes}")

    print(f"\n   Ингредиентов: было {original_ingredients}, стало {new_ingredients}")
    print(f"   Удалено дубликатов: {original_ingredients - new_ingredients}")

    print(f"\n   Связей: было {original_links}, стало {new_links}")
    print(f"   Удалено дубликатов: {original_links - new_links}")

    conn.close()

    print("\n" + "=" * 70)
    print("💡 РЕКОМЕНДАЦИЯ: Добавьте в скрипт заполнения проверку на дубли!")
    print("=" * 70)
    input("\nНажмите Enter для выхода...")


if __name__ == "__main__":
    clean_all_duplicates()