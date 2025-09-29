"""
Тестирование ORM-слоя базы данных
"""
import os
import tempfile
from database_orm import DatabaseORM


def test_orm_functionality():
    # Создаем временный файл для тестирования
    with tempfile.NamedTemporaryFile(delete=False, suffix='.db') as tmp:
        temp_db_path = tmp.name

    try:
        # Создаем экземпляр ORM с временной базой данных
        db = DatabaseORM(temp_db_path)

        # Тестируем логирование файла
        db.log_file("test.wav", "/source/path", "/dest/path", "DRUMS")
        
        # Проверяем статистику
        stats = db.get_statistics()
        print(f"Статистика: {stats}")
        
        # Проверяем последние файлы
        recent_files = db.get_recent_files()
        print(f"Последние файлы: {recent_files}")
        
        # Проверяем поиск файлов
        search_results = db.search_files("test")
        print(f"Результаты поиска: {search_results}")
        
        # Закрываем соединение
        db.close()
        
        print("Тестирование ORM-слоя успешно завершено!")
        
    except Exception as e:
        print(f"Ошибка при тестировании ORM-слоя: {e}")
    
    finally:
        # Удаляем временный файл базы данных
        if os.path.exists(temp_db_path):
            os.remove(temp_db_path)


if __name__ == "__main__":
    test_orm_functionality()