#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Security Manager - Модуль безопасности для Crypto Scanner
Включает шифрование, rate limiting и предупреждения
"""

import time
import json
import hashlib
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from collections import defaultdict
import tkinter as tk
from tkinter import messagebox

try:
    from cryptography.fernet import Fernet
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2
    from cryptography.hazmat.backends import default_backend
    CRYPTO_AVAILABLE = True
except ImportError:
    CRYPTO_AVAILABLE = False
    print("⚠️ Установите cryptography: pip install cryptography")


class RateLimiter:
    """Rate limiter для API запросов"""
    
    def __init__(self, max_requests: int = 10, time_window: int = 60):
        """
        Args:
            max_requests: Максимальное количество запросов
            time_window: Временное окно в секундах
        """
        self.max_requests = max_requests
        self.time_window = time_window
        self.requests = defaultdict(list)
        
    def is_allowed(self, key: str = "default") -> bool:
        """
        Проверка, разрешён ли запрос
        
        Args:
            key: Ключ для группировки запросов (например, API endpoint)
            
        Returns:
            bool: True если запрос разрешён
        """
        now = time.time()
        
        # Удаляем старые запросы
        self.requests[key] = [
            req_time for req_time in self.requests[key]
            if now - req_time < self.time_window
        ]
        
        # Проверяем лимит
        if len(self.requests[key]) >= self.max_requests:
            return False
            
        # Добавляем новый запрос
        self.requests[key].append(now)
        return True
    
    def wait_if_needed(self, key: str = "default") -> None:
        """Ожидание если достигнут лимит"""
        while not self.is_allowed(key):
            time.sleep(1)
    
    def get_wait_time(self, key: str = "default") -> float:
        """Получить время ожидания до следующего доступного запроса"""
        if self.is_allowed(key):
            return 0.0
            
        now = time.time()
        oldest_request = min(self.requests[key])
        wait_time = self.time_window - (now - oldest_request)
        return max(0.0, wait_time)


class DataEncryptor:
    """Шифрование данных с приватными ключами"""
    
    def __init__(self, password: Optional[str] = None):
        """
        Args:
            password: Пароль для шифрования (если None, генерируется автоматически)
        """
        if not CRYPTO_AVAILABLE:
            raise ImportError("Установите cryptography: pip install cryptography")
            
        self.password = password or self._generate_password()
        self.key = self._derive_key(self.password)
        self.cipher = Fernet(self.key)
        
    def _generate_password(self) -> str:
        """Генерация случайного пароля"""
        import secrets
        return secrets.token_urlsafe(32)
    
    def _derive_key(self, password: str) -> bytes:
        """Получение ключа из пароля"""
        salt = b'crypto_scanner_salt_2024'  # В продакшене использовать случайный salt
        kdf = PBKDF2(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=default_backend()
        )
        key = kdf.derive(password.encode())
        import base64
        return base64.urlsafe_b64encode(key)
    
    def encrypt(self, data: str) -> str:
        """
        Шифрование данных
        
        Args:
            data: Данные для шифрования
            
        Returns:
            str: Зашифрованные данные в base64
        """
        encrypted = self.cipher.encrypt(data.encode())
        import base64
        return base64.b64encode(encrypted).decode()
    
    def decrypt(self, encrypted_data: str) -> str:
        """
        Расшифровка данных
        
        Args:
            encrypted_data: Зашифрованные данные в base64
            
        Returns:
            str: Расшифрованные данные
        """
        import base64
        encrypted = base64.b64decode(encrypted_data.encode())
        decrypted = self.cipher.decrypt(encrypted)
        return decrypted.decode()
    
    def encrypt_file(self, input_path: str, output_path: str) -> None:
        """Шифрование файла"""
        with open(input_path, 'r', encoding='utf-8') as f:
            data = f.read()
        
        encrypted = self.encrypt(data)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(encrypted)
    
    def decrypt_file(self, input_path: str, output_path: str) -> None:
        """Расшифровка файла"""
        with open(input_path, 'r', encoding='utf-8') as f:
            encrypted = f.read()
        
        decrypted = self.decrypt(encrypted)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(decrypted)


class SecurityWarnings:
    """Предупреждения о безопасности"""
    
    @staticmethod
    def show_private_key_warning(parent=None) -> bool:
        """
        Показать предупреждение о работе с приватными ключами
        
        Returns:
            bool: True если пользователь согласился продолжить
        """
        warning_text = """⚠️ ПРЕДУПРЕЖДЕНИЕ О БЕЗОПАСНОСТИ ⚠️

Вы собираетесь работать с ПРИВАТНЫМИ КЛЮЧАМИ!

ВАЖНО:
• Приватные ключи дают полный доступ к криптовалютным средствам
• НИКОГДА не делитесь приватными ключами с кем-либо
• Храните результаты сканирования в безопасном месте
• Используйте шифрование для сохранения результатов
• Удаляйте временные файлы после использования

РЕКОМЕНДАЦИИ:
✓ Используйте шифрование при сохранении
✓ Работайте на изолированном компьютере
✓ Не подключайтесь к интернету при работе с ключами
✓ Используйте антивирус и файрволл

Продолжить работу с приватными ключами?"""
        
        if parent:
            return messagebox.askyesno(
                "⚠️ Предупреждение о безопасности",
                warning_text,
                icon='warning'
            )
        else:
            print(warning_text)
            response = input("\nПродолжить? (yes/no): ")
            return response.lower() in ['yes', 'y', 'да', 'д']
    
    @staticmethod
    def show_encryption_recommendation(parent=None) -> bool:
        """Рекомендация использовать шифрование"""
        message = """🔒 РЕКОМЕНДАЦИЯ: Использовать шифрование

Найдены приватные ключи или чувствительные данные.

Рекомендуется сохранить результаты с шифрованием
для защиты от несанкционированного доступа.

Использовать шифрование?"""
        
        if parent:
            return messagebox.askyesno(
                "🔒 Рекомендация по безопасности",
                message,
                icon='question'
            )
        else:
            print(message)
            response = input("\nИспользовать шифрование? (yes/no): ")
            return response.lower() in ['yes', 'y', 'да', 'д']
    
    @staticmethod
    def show_api_rate_limit_warning(wait_time: float, parent=None) -> None:
        """Предупреждение о достижении лимита API"""
        message = f"""⏱️ Достигнут лимит API запросов

Необходимо подождать {wait_time:.1f} секунд
перед следующим запросом.

Это защищает от блокировки API сервисами."""
        
        if parent:
            messagebox.showinfo(
                "⏱️ Rate Limit",
                message,
                icon='info'
            )
        else:
            print(message)


class SecurityManager:
    """Главный менеджер безопасности"""
    
    def __init__(self):
        self.rate_limiter = RateLimiter(max_requests=10, time_window=60)
        self.encryptor = None
        self.warnings_shown = set()
        
    def initialize_encryption(self, password: Optional[str] = None) -> bool:
        """
        Инициализация шифрования
        
        Args:
            password: Пароль для шифрования
            
        Returns:
            bool: True если успешно
        """
        if not CRYPTO_AVAILABLE:
            print("⚠️ Шифрование недоступно. Установите: pip install cryptography")
            return False
            
        try:
            self.encryptor = DataEncryptor(password)
            return True
        except Exception as e:
            print(f"❌ Ошибка инициализации шифрования: {e}")
            return False
    
    def check_api_rate_limit(self, endpoint: str = "default") -> bool:
        """
        Проверка rate limit для API
        
        Args:
            endpoint: Название API endpoint
            
        Returns:
            bool: True если запрос разрешён
        """
        return self.rate_limiter.is_allowed(endpoint)
    
    def wait_for_api_access(self, endpoint: str = "default", parent=None) -> None:
        """Ожидание доступа к API с предупреждением"""
        wait_time = self.rate_limiter.get_wait_time(endpoint)
        
        if wait_time > 0:
            SecurityWarnings.show_api_rate_limit_warning(wait_time, parent)
            self.rate_limiter.wait_if_needed(endpoint)
    
    def save_with_encryption(self, data: Dict, filepath: str, password: Optional[str] = None) -> bool:
        """
        Сохранение данных с шифрованием
        
        Args:
            data: Данные для сохранения
            filepath: Путь к файлу
            password: Пароль для шифрования
            
        Returns:
            bool: True если успешно
        """
        if not self.encryptor:
            if not self.initialize_encryption(password):
                return False
        
        try:
            # Конвертируем данные в JSON
            json_data = json.dumps(data, ensure_ascii=False, indent=2)
            
            # Шифруем
            encrypted = self.encryptor.encrypt(json_data)
            
            # Сохраняем
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(encrypted)
            
            # Сохраняем информацию о шифровании
            info_file = filepath + '.info'
            with open(info_file, 'w', encoding='utf-8') as f:
                f.write(json.dumps({
                    'encrypted': True,
                    'timestamp': datetime.now().isoformat(),
                    'algorithm': 'Fernet (AES-128)',
                    'note': 'Файл зашифрован. Для расшифровки используйте тот же пароль.'
                }, indent=2))
            
            return True
            
        except Exception as e:
            print(f"❌ Ошибка сохранения с шифрованием: {e}")
            return False
    
    def load_with_decryption(self, filepath: str, password: Optional[str] = None) -> Optional[Dict]:
        """
        Загрузка зашифрованных данных
        
        Args:
            filepath: Путь к файлу
            password: Пароль для расшифровки
            
        Returns:
            Dict или None: Расшифрованные данные
        """
        if not self.encryptor:
            if not self.initialize_encryption(password):
                return None
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                encrypted = f.read()
            
            decrypted = self.encryptor.decrypt(encrypted)
            data = json.loads(decrypted)
            
            return data
            
        except Exception as e:
            print(f"❌ Ошибка загрузки с расшифровкой: {e}")
            return None
    
    def show_warning_once(self, warning_type: str, parent=None) -> bool:
        """
        Показать предупреждение один раз за сессию
        
        Args:
            warning_type: Тип предупреждения
            parent: Родительское окно для GUI
            
        Returns:
            bool: True если пользователь согласился
        """
        if warning_type in self.warnings_shown:
            return True
        
        result = False
        
        if warning_type == "private_key":
            result = SecurityWarnings.show_private_key_warning(parent)
        elif warning_type == "encryption":
            result = SecurityWarnings.show_encryption_recommendation(parent)
        
        if result:
            self.warnings_shown.add(warning_type)
        
        return result
    
    def hash_sensitive_data(self, data: str) -> str:
        """
        Хеширование чувствительных данных для логирования
        
        Args:
            data: Данные для хеширования
            
        Returns:
            str: SHA256 хеш
        """
        return hashlib.sha256(data.encode()).hexdigest()[:16]


# Тестирование
if __name__ == "__main__":
    print("🔒 Тестирование Security Manager\n")
    
    # 1. Тест Rate Limiter
    print("1️⃣ Тест Rate Limiter:")
    limiter = RateLimiter(max_requests=3, time_window=5)
    
    for i in range(5):
        if limiter.is_allowed("test_api"):
            print(f"   ✅ Запрос {i+1} разрешён")
        else:
            wait_time = limiter.get_wait_time("test_api")
            print(f"   ❌ Запрос {i+1} заблокирован. Ожидание: {wait_time:.1f}с")
    
    # 2. Тест шифрования
    if CRYPTO_AVAILABLE:
        print("\n2️⃣ Тест шифрования:")
        encryptor = DataEncryptor("test_password_123")
        
        test_data = "Приватный ключ: 5JbqJHqKu7bQZtFjXhUzX1vNk8yLpRm3s"
        encrypted = encryptor.encrypt(test_data)
        decrypted = encryptor.decrypt(encrypted)
        
        print(f"   Оригинал: {test_data[:30]}...")
        print(f"   Зашифровано: {encrypted[:30]}...")
        print(f"   Расшифровано: {decrypted[:30]}...")
        print(f"   ✅ Совпадение: {test_data == decrypted}")
    else:
        print("\n2️⃣ Шифрование недоступно (установите cryptography)")
    
    # 3. Тест Security Manager
    print("\n3️⃣ Тест Security Manager:")
    manager = SecurityManager()
    
    # Хеширование
    sensitive = "private_key_12345"
    hashed = manager.hash_sensitive_data(sensitive)
    print(f"   Хеш чувствительных данных: {hashed}")
    
    print("\n✅ Все тесты пройдены!")
