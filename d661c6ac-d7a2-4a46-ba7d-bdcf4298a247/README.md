# 🔐 Crypto Scanner Pro v2.1

Профессиональный инструмент для сканирования и валидации криптовалютных данных с графическим интерфейсом.

![Python](https://img.shields.io/badge/Python-3.7+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Status](https://img.shields.io/badge/Status-Active-success.svg)

## ✨ Основные возможности

### 🎯 Функциональность
- ✅ **9 криптовалютных сетей** - Bitcoin, Ethereum, BSC, Polygon, Fantom, Avalanche, MoonRiver, MoonBeam, Cronos
- ✅ **4 типа данных** - Приватные ключи, адреса, публичные ключи, мнемонические фразы
- ✅ **Реальная проверка балансов** - через публичные API блокчейнов
- ✅ **Множественный выбор** - сканирование нескольких типов и сетей одновременно

### 📊 Экспорт данных
- ✅ **JSON** - структурированные данные
- ✅ **CSV** - для Excel и таблиц
- ✅ **XLSX** - Excel с форматированием и цветами
- ✅ **TXT** - простой текстовый формат

### 🎨 Интерфейс
- ✅ **Drag-and-drop** - перетаскивание файлов в окно
- ✅ **Фильтрация** - поиск по результатам
- ✅ **История** - отслеживание всех сканирований
- ✅ **Статистика** - детальная аналитика в реальном времени
- ✅ **Цветовое кодирование** - визуальное различие валидных/невалидных данных

### 🔧 Технические особенности
- ✅ **Многопоточность** - быстрая обработка больших файлов
- ✅ **HTML/EML парсинг** - извлечение данных из email и веб-страниц
- ✅ **Graceful degradation** - работа даже без опциональных модулей
- ✅ **Автосохранение настроек** - сохранение конфигурации между сессиями

## 🚀 Быстрый старт

### Установка

```bash
# Клонирование репозитория
git clone https://github.com/your-repo/crypto-scanner.git
cd crypto-scanner

# Установка зависимостей
pip install -r requirements.txt

# Запуск приложения
python scanner_gui.py
```

### Использование

1. **Выберите источник данных** - файл или папку
2. **Выберите тип сканирования** - что искать
3. **Выберите сети** - где искать
4. **Нажмите "Старт"** - начать сканирование
5. **Сохраните результаты** - экспорт в нужном формате

## 📋 Требования

### Обязательные
- Python 3.7+
- tkinter (обычно идет с Python)

### Рекомендуемые
```bash
pip install beautifulsoup4  # Для HTML/EML файлов
pip install openpyxl        # Для Excel экспорта
pip install requests        # Для проверки балансов
```

## 📚 Документация

- [📖 Инструкция по установке](INSTALL.md)
- [🚀 Руководство по запуску](run_instructions.md)
- [📝 История изменений](CHANGELOG.md)
- [📊 Анализ криптовалют](cryptocurrency_analysis.md)
- [🔧 Документация паттернов](patterns_documentation.md)

## 🎯 Примеры использования

### Сканирование файла

```python
from crypto_patterns import CryptoPatterns

patterns = CryptoPatterns()

# Валидация Bitcoin адреса
is_valid, format_type = patterns.validate(
    "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa",
    "bitcoin",
    "address"
)
print(f"Валидный: {is_valid}, Формат: {format_type}")
```

### Проверка баланса

```python
from balance_checker import BalanceChecker

checker = BalanceChecker()

# Проверка баланса Ethereum
result = checker.check_balance(
    "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
    "ethereum"
)
print(f"Баланс: {result['formatted']}")
```

### Экстракция данных

```python
from crypto_extractor import CryptoExtractor

text = "Bitcoin: 1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa"
results = CryptoExtractor.extract(text)

for item in results:
    print(f"{item['type']}: {item['value']}")
```

## 🌟 Новое в версии 2.1

### ✨ Добавлено
- 📊 **Excel экспорт** с форматированием
- 🎨 **Drag-and-drop** поддержка
- 🔍 **Фильтрация результатов**
- 📈 **История сканирований**
- 📊 **Детальная статистика**

### 🐛 Исправлено
- ✅ Незавершенная функция `add_result_to_tree`
- ✅ Проблема с `hashlib.sha3_256`
- ✅ Обработка ошибок импорта
- ✅ Поддержка HTML/EML файлов

### 🔧 Улучшено
- ⚡ Производительность сканирования
- 🎨 Визуальное оформление
- 📝 Документация
- 🔒 Обработка ошибок

## 📊 Поддерживаемые криптовалюты

### Bitcoin и форки
- Bitcoin (BTC) - Legacy, SegWit, Bech32
- Bitcoin Cash (BCH)
- Bitcoin SV (BSV)
- Litecoin (LTC)
- Dogecoin (DOGE)
- Dash (DASH)

### Ethereum и EVM
- Ethereum (ETH)
- Ethereum Classic (ETC)
- Binance Smart Chain (BSC)
- Polygon (MATIC)
- Avalanche C-Chain (AVAX)
- Arbitrum (ARB)
- Optimism (OP)
- Fantom (FTM)

### Другие сети
- Solana (SOL)
- Tron (TRX)
- Ripple (XRP)
- Cardano (ADA)
- Polkadot (DOT)
- Monero (XMR)
- И многие другие...

**Всего: 41 уникальная криптовалюта, 96 паттернов валидации**

## 🎮 Горячие клавиши

| Комбинация | Действие |
|------------|---------|
| `Ctrl+N` | Новый проект |
| `Ctrl+O` | Открыть проект |
| `Ctrl+E` | Экспорт результатов |
| `Ctrl+Q` | Выход |
| `Правый клик` | Контекстное меню |

## 🔧 Настройки

### Производительность
- **Потоки**: 1-16 (по умолчанию 4)
- **Задержка**: 0-1000 мс (по умолчанию 100)
- **Таймаут**: 5-300 сек (по умолчанию 30)

### Опции
- ✅ Подробный вывод
- ✅ Сохранять только найденные
- ✅ Автосохранение настроек

## 📁 Структура проекта

```
crypto-scanner/
├── scanner_gui.py           # Главное GUI приложение
├── crypto_patterns.py       # Паттерны валидации
├── crypto_extractor.py      # Экстрактор данных
├── balance_checker.py       # Проверка балансов
├── requirements.txt         # Зависимости
├── README.md               # Этот файл
├── INSTALL.md              # Инструкция по установке
├── CHANGELOG.md            # История изменений
├── run_instructions.md     # Руководство по запуску
└── test_data.txt           # Тестовые данные
```

## 🐛 Решение проблем

### Tkinter не найден
```bash
# Ubuntu/Debian
sudo apt-get install python3-tk

# macOS
brew install python-tk
```

### ModuleNotFoundError
```bash
pip install --upgrade -r requirements.txt
```

### Encoding errors
Убедитесь что файлы в UTF-8 кодировке

## 🤝 Вклад в проект

Мы приветствуем вклад в проект! Пожалуйста:

1. Fork репозитория
2. Создайте feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit изменения (`git commit -m 'Add some AmazingFeature'`)
4. Push в branch (`git push origin feature/AmazingFeature`)
5. Откройте Pull Request

## 📄 Лицензия

Этот проект распространяется под лицензией MIT. См. файл `LICENSE` для деталей.

## 👥 Авторы

- **Разработчик** - Crypto Scanner Team
- **GitHub** - [kolokolgf09-source/parnj](https://github.com/kolokolgf09-source/parnj)

## 🙏 Благодарности

- Сообществу Python за отличные библиотеки
- Всем тестировщикам и контрибьюторам
- Блокчейн сообществу за открытые API

## 📞 Поддержка

- 📧 Email: support@cryptoscanner.pro
- 💬 Telegram: @cryptoscanner
- 🐛 Issues: [GitHub Issues](https://github.com/your-repo/crypto-scanner/issues)

---

**⭐ Если проект вам помог, поставьте звезду на GitHub!**

**🔐 Crypto Scanner Pro - Ваш надежный инструмент для работы с криптовалютами**

---

*Последнее обновление: 10 ноября 2024*
