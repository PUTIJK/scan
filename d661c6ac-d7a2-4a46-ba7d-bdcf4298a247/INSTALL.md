# 🚀 Инструкция по установке Crypto Scanner Pro

## 📋 Системные требования

- **Python**: 3.7 или выше
- **ОС**: Windows, macOS, Linux
- **RAM**: минимум 2 GB
- **Диск**: 100 MB свободного места

## 🔧 Установка

### Шаг 1: Клонирование репозитория

```bash
git clone https://github.com/your-repo/crypto-scanner.git
cd crypto-scanner
```

### Шаг 2: Создание виртуального окружения (рекомендуется)

#### Windows:
```bash
python -m venv venv
venv\Scripts\activate
```

#### macOS/Linux:
```bash
python3 -m venv venv
source venv/bin/activate
```

### Шаг 3: Установка зависимостей

#### Базовая установка (минимум):
```bash
pip install -r requirements.txt
```

#### Или установка вручную:
```bash
# Обязательные
pip install beautifulsoup4 lxml requests

# Для Excel экспорта
pip install openpyxl xlsxwriter

# Для расширенной валидации (опционально)
pip install base58 eth-hash

# Для анализа данных (опционально)
pip install pandas
```

### Шаг 4: Проверка установки

```bash
python -c "import tkinter; print('✅ Tkinter работает')"
python -c "import bs4; print('✅ BeautifulSoup4 установлен')"
python -c "import openpyxl; print('✅ openpyxl установлен')"
```

## 🎯 Быстрый старт

### Запуск GUI приложения:
```bash
python scanner_gui.py
```

### Тестирование модулей:
```bash
# Тест паттернов
python crypto_patterns.py

# Тест экстрактора
python crypto_extractor.py

# Тест проверки балансов
python balance_checker.py
```

## 🐛 Решение проблем

### Проблема: Tkinter не найден

#### Ubuntu/Debian:
```bash
sudo apt-get update
sudo apt-get install python3-tk
```

#### macOS:
```bash
brew install python-tk
```

#### Windows:
Переустановите Python с официального сайта, убедитесь что выбрана опция "tcl/tk and IDLE"

### Проблема: ModuleNotFoundError

```bash
# Переустановите все зависимости
pip install --upgrade --force-reinstall -r requirements.txt
```

### Проблема: Permission denied

#### Linux/macOS:
```bash
chmod +x scanner_gui.py
python3 scanner_gui.py
```

#### Windows:
Запустите командную строку от имени администратора

### Проблема: Encoding errors

Убедитесь что ваши файлы в UTF-8 кодировке:
```bash
# Linux/macOS
file -i your_file.txt

# Конвертация в UTF-8
iconv -f WINDOWS-1251 -t UTF-8 input.txt > output.txt
```

## 📦 Опциональные компоненты

### Для drag-and-drop (Windows):
```bash
pip install tkinterdnd2
```

### Для улучшенной производительности:
```bash
pip install multiprocessing-logging
```

### Для тестирования:
```bash
pip install pytest pytest-cov
```

## 🔄 Обновление

```bash
git pull origin main
pip install --upgrade -r requirements.txt
```

## 📝 Проверка версий

```bash
python --version
pip --version
pip list | grep beautifulsoup4
pip list | grep openpyxl
```

## ✅ Готово!

После успешной установки вы можете запустить приложение:

```bash
python scanner_gui.py
```

Или создать ярлык для быстрого запуска.

## 🆘 Поддержка

Если у вас возникли проблемы:
1. Проверьте что все зависимости установлены
2. Убедитесь что используете Python 3.7+
3. Попробуйте переустановить в виртуальном окружении
4. Создайте issue на GitHub с описанием проблемы

---

**Успешной работы с Crypto Scanner Pro! 🎉**
