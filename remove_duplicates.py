import sqlite3

def remove_duplicates():
    """Удаляет дубликаты рецептов из базы данных"""
    
    conn = sqlite3.connect('recipes.db')
    cursor = conn.cursor()
    
    print("🔍 Проверяем текущее состояние базы данных...")
    
    # Считаем общее количество записей
    cursor.execute('SELECT COUNT(*) FROM recipes')
    total_before = cursor.fetchone()[0]
    print(f"Всего записей до очистки: {total_before}")
    
    # Считаем количество дублей
    cursor.execute('''
    SELECT COUNT(*) - COUNT(DISTINCT name, ingredients, instructions, category, cooking_time) 
    FROM recipes
    ''')
    duplicates_count = cursor.fetchone()[0]
    print(f"Найдено дубликатов: {duplicates_count}")
    
    if duplicates_count == 0:
        print("✅ Дубликаты не найдены!")
        conn.close()
        return
    
    # Удаляем дубликаты, оставляя первую запись
    cursor.execute('''
    DELETE FROM recipes 
    WHERE rowid NOT IN (
        SELECT MIN(rowid) 
        FROM recipes 
        GROUP BY name, ingredients, instructions, category, cooking_time
    )
    ''')
    
    deleted = cursor.rowcount
    conn.commit()
    
    # Считаем оставшиеся записи
    cursor.execute('SELECT COUNT(*) FROM recipes')
    total_after = cursor.fetchone()[0]
    
    # Сбрасываем автоинкремент id
    cursor.execute('DELETE FROM sqlite_sequence WHERE name="recipes"')
    cursor.execute('UPDATE recipes SET id = ROW_NUMBER() OVER (ORDER BY rowid)')
    
    conn.commit()
    conn.close()
    
    print(f"✅ Удалено {deleted} дубликатов")
    print(f"📊 Осталось {total_after} уникальных рецептов")
    print(f"🗑️ Удалено {deleted} записей")
    print("🔄 ID рецептов перестроены")

def show_recipes():
    """Показывает все рецепты после очистки"""
    
    conn = sqlite3.connect('recipes.db')
    cursor = conn.cursor()
    
    cursor.execute('SELECT id, name, category, cooking_time FROM recipes ORDER BY id')
    recipes = cursor.fetchall()
    
    print("\n📋 СПИСОК РЕЦЕПТОВ:")
    print("=" * 50)
    
    if not recipes:
        print("Нет рецептов в базе данных")
    else:
        for recipe in recipes:
            print(f"ID: {recipe[0]:3} | {recipe[1]:30} | {recipe[2]:10} | {recipe[3]} мин")
    
    conn.close()

if __name__ == "__main__":
    remove_duplicates()
    show_recipes()
