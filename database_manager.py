import sqlite3
import os
from config import Config
from database_orm import DatabaseORM

class DatabaseManager:
    def __init__(self, db_path=None):
        # Используем ORM-слой вместо прямых SQL-запросов
        self.orm = DatabaseORM(db_path)

    def create_table(self):
        # Создание таблицы теперь обрабатывается ORM-слоем
        pass

    def log_file(self, filename, src, dst, category):
        """Логирование перемещенного файла"""
        self.orm.log_file(filename, src, dst, category)

    def get_statistics(self):
        """Получение статистики"""
        return self.orm.get_statistics()

    def get_recent_files(self, limit=10):
        """Получение последних обработанных файлов"""
        return self.orm.get_recent_files(limit)

    def search_files(self, query):
        """Поиск файлов по имени"""
        return self.orm.search_files(query)

    def close(self):
        """Закрытие соединения с базой данных"""
        self.orm.close()