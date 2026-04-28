import random
import string

# Генерация случайной строки из строчных букв
def generate_random_string(length: int = 10) -> str:

    return "".join(random.choices(string.ascii_lowercase, k=length))

# Генерация данных нового пользователя с уникальным email  
def generate_user_data() -> dict:
    
    suffix = generate_random_string(8)
    return {
        "email": f"test_user_{suffix}@yandex.ru",
        "password": "password123",
        "name": f"TestUser{suffix}",
    }