"""
ORM-слой для базы данных с использованием SQLAlchemy
"""
from sqlalchemy import create_engine, Column, Integer, String, DateTime, BigInteger
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os
from config import Config


Base = declarative_base()


class SortedFile(Base):
    """
    Модель для хранения информации о перемещенных файлах
    """
    __tablename__ = 'sorted_files'

    id = Column(Integer, primary_key=True, autoincrement=True)
    filename = Column(String(255), nullable=False)
    source_path = Column(String(500), nullable=False)
    destination_path = Column(String(500), nullable=False)
    category = Column(String(100), nullable=False)
    file_size = Column(BigInteger)
    timestamp = Column(DateTime, default=datetime.utcnow)


class DatabaseORM:
    """
    ORM-слой для работы с базой данных
    """
    def __init__(self, db_path=None):
        if db_path is None:
            # Используем путь из конфигурации
            db_dir = os.path.dirname(Config.DATABASE_PATH)
            os.makedirs(db_dir, exist_ok=True)
            db_path = Config.DATABASE_PATH
        
        # Создаем путь к базе данных с префиксом sqlite:///
        self.engine = create_engine(f'sqlite:///{db_path}', echo=False)
        Base.metadata.create_all(self.engine)
        Session = sessionmaker(bind=self.engine)
        self.session = Session()

    def log_file(self, filename, src, dst, category):
        """Логирование перемещенного файла"""
        try:
            file_size = os.path.getsize(dst) if os.path.exists(dst) else 0
            
            sorted_file = SortedFile(
                filename=filename,
                source_path=src,
                destination_path=dst,
                category=category,
                file_size=file_size
            )
            
            self.session.add(sorted_file)
            self.session.commit()
            
        except Exception as e:
            print(f"Ошибка логирования файла {filename}: {e}")
            self.session.rollback()

    def get_statistics(self):
        """Получение статистики"""
        try:
            # Общее количество файлов
            total_files = self.session.query(SortedFile).count()
            
            # Статистика по категориям
            from sqlalchemy import func
            categories = self.session.query(
                SortedFile.category,
                func.count(SortedFile.id).label('count'),
                func.sum(SortedFile.file_size).label('total_size')
            ).group_by(SortedFile.category).order_by(func.count(SortedFile.id).desc()).all()
            
            # Общий размер
            total_size_result = self.session.query(func.sum(SortedFile.file_size)).scalar()
            total_size = total_size_result if total_size_result is not None else 0
            
            return {
                "total_files": total_files,
                "total_size": total_size,
                "categories": categories
            }
        except Exception as e:
            print(f"Ошибка получения статистики: {e}")
            return {
                "total_files": 0,
                "total_size": 0,
                "categories": []
            }

    def get_recent_files(self, limit=10):
        """Получение последних обработанных файлов"""
        try:
            recent_files = self.session.query(
                SortedFile.filename,
                SortedFile.category,
                SortedFile.timestamp
            ).order_by(SortedFile.timestamp.desc()).limit(limit).all()
            
            return recent_files
        except Exception as e:
            print(f"Ошибка получения последних файлов: {e}")
            return []

    def search_files(self, query):
        """Поиск файлов по имени"""
        try:
            search_pattern = f"%{query}%"
            files = self.session.query(
                SortedFile.filename,
                SortedFile.category,
                SortedFile.destination_path,
                SortedFile.timestamp
            ).filter(SortedFile.filename.like(search_pattern)).order_by(
                SortedFile.timestamp.desc()
            ).all()
            
            return files
        except Exception as e:
            print(f"Ошибка поиска файлов: {e}")
            return []

    def close(self):
        """Закрытие сессии базы данных"""
        if self.session:
            self.session.close()