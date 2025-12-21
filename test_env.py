import os

print("=== Все переменные окружения ===")
for key, value in sorted(os.environ.items()):
    print(f"{key}: {'***скрыто***' if 'TOKEN' in key else value}")

print("\n=== Ищем TOKEN ===")
token = os.getenv('TOKEN')
print(f"TOKEN из окружения: {'НЕТ' if token is None else 'ЕСТЬ'}")
print(f"Длина токена: {len(token) if token else 0}")
if token:
    print(f"Первые 10 символов: {token[:10]}...")

print("\n=== Из config.py ===")
try:
    from config import TOKEN as config_token
    print(f"TOKEN из config: {'НЕТ' if config_token is None else 'ЕСТЬ'}")
except ImportError as e:
    print(f"Ошибка импорта config: {e}")