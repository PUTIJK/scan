@echo off
chcp 65001 >nul
title Crypto Scanner Pro - Запуск
color 0A

echo.
echo ═══════════════════════════════════════════════════════════
echo     🔐 CRYPTO SCANNER PRO v2.1
echo ═══════════════════════════════════════════════════════════
echo.
echo 🚀 Запуск программы...
echo.

REM Переходим в директорию со скриптом
cd /d "%~dp0"

REM Проверяем наличие Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ ОШИБКА: Python не найден!
    echo.
    echo Установите Python с https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

echo ✅ Python найден
echo.

REM Проверяем зависимости
echo 📦 Проверка зависимостей...
python -c "import tkinter" >nul 2>&1
if errorlevel 1 (
    echo ❌ tkinter не найден
    pause
    exit /b 1
)

python -c "import bs4" >nul 2>&1
if errorlevel 1 (
    echo ⚠️  BeautifulSoup4 не установлен
    echo    Установка: pip install beautifulsoup4
    echo.
)

python -c "import openpyxl" >nul 2>&1
if errorlevel 1 (
    echo ⚠️  openpyxl не установлен (Excel экспорт недоступен)
    echo    Установка: pip install openpyxl
    echo.
)

echo ✅ Основные зависимости проверены
echo.

REM Показываем статистику файлов
echo 📊 СТАТИСТИКА ПРОЕКТА:
echo ═══════════════════════════════════════════════════════════
echo.

if exist scanner_gui.py (
    echo ✅ scanner_gui.py - Главное приложение
) else (
    echo ❌ scanner_gui.py НЕ НАЙДЕН!
    pause
    exit /b 1
)

if exist crypto_patterns.py (
    echo ✅ crypto_patterns.py - Паттерны валидации
)

if exist statistics_manager.py (
    echo ✅ statistics_manager.py - Модуль статистики
)

if exist balance_checker.py (
    echo ✅ balance_checker.py - Проверка балансов
)

if exist crypto_extractor.py (
    echo ✅ crypto_extractor.py - Экстрактор данных
)

echo.
echo 📁 Тестовые файлы:
if exist test_scan.txt echo    ✅ test_scan.txt
if exist test_data.csv echo    ✅ test_data.csv
if exist test_data.json echo    ✅ test_data.json
if exist test_all_types.txt echo    ✅ test_all_types.txt

echo.
echo ═══════════════════════════════════════════════════════════
echo.
echo 🎯 Запуск Crypto Scanner Pro...
echo.
echo Окно программы откроется через 2 секунды...
timeout /t 2 >nul

REM Запускаем программу
python scanner_gui.py

REM Если программа закрылась с ошибкой
if errorlevel 1 (
    echo.
    echo ═══════════════════════════════════════════════════════════
    echo ❌ ПРОГРАММА ЗАВЕРШИЛАСЬ С ОШИБКОЙ
    echo ═══════════════════════════════════════════════════════════
    echo.
    echo Проверьте ошибки выше
    echo.
    pause
)

echo.
echo ═══════════════════════════════════════════════════════════
echo ✅ Программа завершена
echo ═══════════════════════════════════════════════════════════
echo.
pause
