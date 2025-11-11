import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import time
from datetime import datetime
import json
import os
import csv
from pathlib import Path
import hashlib
import re
from crypto_patterns import CryptoPatterns
from statistics_manager import StatisticsManager

# Optional imports with error handling
try:
    from bs4 import BeautifulSoup
    BS4_AVAILABLE = True
except ImportError:
    BS4_AVAILABLE = False
    print("⚠️ BeautifulSoup4 не установлен. Установите: pip install beautifulsoup4")
    print("   HTML/EML файлы не будут обрабатываться корректно.")

try:
    import email
    EMAIL_AVAILABLE = True
except ImportError:
    EMAIL_AVAILABLE = False
    print("⚠️ Модуль email недоступен.")

try:
    import openpyxl
    EXCEL_AVAILABLE = True
except ImportError:
    EXCEL_AVAILABLE = False
    print("⚠️ openpyxl не установлен. Excel экспорт недоступен. Установите: pip install openpyxl")

# Security manager (optional)
SECURITY_AVAILABLE = False  # Отключен по умолчанию

class CryptoScannerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Crypto Scanner Pro - Интерфейс для проекта parnj")
        self.root.geometry("1920x1080")  # Увеличено для больших шрифтов
        self.root.resizable(True, True)
        
        # Variables
        self.is_scanning = False
        self.selected_file = ""
        self.selected_folder = ""
        
        # Scan type checkboxes (multiple selection)
        self.scan_type_private_key = tk.BooleanVar(value=True)
        self.scan_type_address = tk.BooleanVar(value=False)
        self.scan_type_public_key = tk.BooleanVar(value=False)
        self.scan_type_mnemonic = tk.BooleanVar(value=False)
        
        # Network checkboxes (multiple selection)
        self.network_ethereum = tk.BooleanVar(value=True)
        self.network_bitcoin = tk.BooleanVar(value=False)
        self.network_bsc = tk.BooleanVar(value=False)
        self.network_polygon = tk.BooleanVar(value=False)
        self.network_fantom = tk.BooleanVar(value=False)
        self.network_avalanche = tk.BooleanVar(value=False)
        self.network_moonriver = tk.BooleanVar(value=False)
        self.network_moonbeam = tk.BooleanVar(value=False)
        self.network_cronos = tk.BooleanVar(value=False)
        
        # Initialize statistics manager
        self.stats = StatisticsManager(root)
        
        # Shortcuts to statistics variables for compatibility
        self.loaded_count = self.stats.loaded_count
        self.verified_count = self.stats.verified_count
        self.found_count = self.stats.found_count
        self.remaining_count = self.stats.remaining_count
        self.speed_var = self.stats.speed_var
        self.elapsed_time_var = self.stats.elapsed_time_var
        self.progress_var = self.stats.progress_var
        self.status_var = self.stats.status_var
        
        # Results storage
        self.scan_results = []
        self.scan_history = []  # История сканирований

        # Initialize crypto patterns
        self.crypto_patterns = CryptoPatterns()
        
        # Initialize security manager
        if SECURITY_AVAILABLE:
            self.security_manager = SecurityManager()
        else:
            self.security_manager = None
        
        # Create styles
        self.setup_styles()
        
        # Create widgets
        self.create_widgets()
        self.create_menu()
        
        # Load settings
        self.load_settings()
        
    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure button styles
        style.configure("Success.TButton", 
                       background="#4CAF50", 
                       foreground="white",
                       font=("Arial", 10, "bold"))
        style.map("Success.TButton",
                 background=[('active', '#45a049')])
        
        style.configure("Danger.TButton", 
                       background="#f44336", 
                       foreground="white",
                       font=("Arial", 10, "bold"))
        style.map("Danger.TButton",
                 background=[('active', '#da190b')])
        
        style.configure("Info.TButton", 
                       background="#2196F3", 
                       foreground="white",
                       font=("Arial", 10, "bold"))
        style.map("Info.TButton",
                 background=[('active', '#0b7dda')])
        
    def create_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Файл", menu=file_menu)
        file_menu.add_command(label="Новый проект", command=self.new_project, accelerator="Ctrl+N")
        file_menu.add_command(label="Открыть проект", command=self.open_project, accelerator="Ctrl+O")
        file_menu.add_separator()
        file_menu.add_command(label="Экспорт результатов", command=self.export_results, accelerator="Ctrl+E")
        file_menu.add_separator()
        file_menu.add_command(label="Выход", command=self.root.quit, accelerator="Ctrl+Q")
        
        # Edit menu
        edit_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Правка", menu=edit_menu)
        edit_menu.add_command(label="Очистить результаты", command=self.clear_results)
        edit_menu.add_command(label="Настройки", command=self.show_settings)
        
        # View menu
        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Вид", menu=view_menu)
        view_menu.add_command(label="История сканирований", command=self.show_history)
        view_menu.add_command(label="Статистика", command=self.show_statistics)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Справка", menu=help_menu)
        help_menu.add_command(label="Инструкция", command=self.show_help)
        help_menu.add_command(label="О программе", command=self.show_about)
        
        # Keyboard shortcuts
        self.root.bind('<Control-n>', lambda e: self.new_project())
        self.root.bind('<Control-o>', lambda e: self.open_project())
        self.root.bind('<Control-e>', lambda e: self.export_results())
        self.root.bind('<Control-q>', lambda e: self.root.quit())
        
    def create_widgets(self):
        # Main container with notebook
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # Tab 1: Основные настройки
        self.tab_main = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_main, text="Основные настройки")
        self.create_main_tab()
        
        # Tab 2: Дополнительно
        self.tab_advanced = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_advanced, text="Дополнительно")
        self.create_advanced_tab()
        
        # Bottom panel with statistics and controls
        bottom_frame = ttk.Frame(main_frame)
        bottom_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        bottom_frame.columnconfigure(0, weight=1)
        bottom_frame.rowconfigure(0, weight=1)
        
        # Left panel - Statistics
        stats_frame = ttk.LabelFrame(bottom_frame, text="Статистика в реальном времени", padding="10")
        stats_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))
        
        self.create_statistics_panel(stats_frame)
        
        # Right panel - Results
        results_frame = ttk.LabelFrame(bottom_frame, text="Результаты сканирования", padding="10")
        results_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        results_frame.columnconfigure(0, weight=1)
        results_frame.rowconfigure(1, weight=1)
        
        self.create_results_panel(results_frame)
        
        # Status bar
        self.status_var = tk.StringVar(value="Готов к работе")
        self.progress_var = tk.DoubleVar()
        
        status_frame = ttk.Frame(main_frame)
        status_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(10, 0))
        status_frame.columnconfigure(0, weight=1)
        
        self.progress_bar = ttk.Progressbar(status_frame, variable=self.progress_var, 
                                           maximum=100, length=400, mode='determinate')
        self.progress_bar.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 10))
        
        status_bar = ttk.Label(status_frame, textvariable=self.status_var, relief="sunken", anchor="w")
        status_bar.grid(row=0, column=1, sticky=(tk.W, tk.E))
        
        # Time display
        self.time_var = tk.StringVar(value="Время: 00:00:00")
        ttk.Label(status_frame, textvariable=self.time_var).grid(row=0, column=2, padx=(10, 0))
        
        # Update time display
        self.update_time()
        
        # StatisticsManager автоматически запускает process_queue() при инициализации
        
    def create_main_tab(self):
        # File/Folder Selection Section
        selection_frame = ttk.LabelFrame(self.tab_main, text="Выбор источника данных", padding="15")
        selection_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=10, pady=10)
        selection_frame.columnconfigure(1, weight=1)
        
        # File selection with drag-and-drop hint
        ttk.Label(selection_frame, text="Выбрать файл:", font=("Arial", 10, "bold")).grid(
            row=0, column=0, sticky=tk.W, padx=(0, 10), pady=5)
        self.file_label = ttk.Label(selection_frame, text="Файл не выбран", relief="sunken", 
                                   anchor="w", background="white")
        self.file_label.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 10), pady=5)
        
        # Drag-and-drop would require tkinterdnd2 library
        # Install with: pip install tkinterdnd2
        # Disabled for now to avoid dependency issues
        
        ttk.Button(selection_frame, text="Обзор...", command=self.select_file,
                  style="Info.TButton").grid(row=0, column=2, pady=5)
        
        # Folder selection
        ttk.Label(selection_frame, text="Выбрать папку:", font=("Arial", 10, "bold")).grid(
            row=1, column=0, sticky=tk.W, padx=(0, 10), pady=(10, 5))
        self.folder_label = ttk.Label(selection_frame, text="Папка не выбрана", relief="sunken", 
                                     anchor="w", background="white")
        self.folder_label.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(0, 10), pady=(10, 5))
        ttk.Button(selection_frame, text="Обзор...", command=self.select_folder,
                  style="Info.TButton").grid(row=1, column=2, pady=(10, 5))
        
        # Quick info
        info_text = "Поддерживаемые форматы: .txt, .csv, .json, .html, .htm, .eml"
        ttk.Label(selection_frame, text=info_text, foreground="gray").grid(
            row=2, column=0, columnspan=3, sticky=tk.W, pady=(5, 0))
        
        # Scan Type Selection - Multiple selection with checkboxes
        scan_frame = ttk.LabelFrame(self.tab_main, text="Тип сканирования (можно выбрать несколько)", padding="15")
        scan_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), padx=10, pady=10)
        
        ttk.Label(scan_frame, text="Выберите типы данных для сканирования:", 
                 font=("Arial", 9, "italic")).grid(row=0, column=0, columnspan=2, sticky=tk.W, padx=10, pady=(0, 10))
        
        scan_types = [
            ("Приватный ключ (Private Key)", self.scan_type_private_key),
            ("Адрес (Address)", self.scan_type_address),
            ("Публичный ключ (Public Key)", self.scan_type_public_key),
            ("Мнемоническая фраза (Mnemonic)", self.scan_type_mnemonic)
        ]
        
        for i, (text, var) in enumerate(scan_types):
            ttk.Checkbutton(scan_frame, text=text, variable=var).grid(
                          row=i+1, column=0, sticky=tk.W, padx=10, pady=5)
        
        # Control Buttons
        control_frame = ttk.LabelFrame(self.tab_main, text="Управление процессом", padding="15")
        control_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), padx=10, pady=10)
        
        button_frame = ttk.Frame(control_frame)
        button_frame.grid(row=0, column=0)
        
        self.start_button = ttk.Button(button_frame, text="▶ Старт", command=self.start_scan, 
                                      style="Success.TButton", width=15)
        self.start_button.grid(row=0, column=0, padx=(0, 10), pady=5)
        
        self.stop_button = ttk.Button(button_frame, text="⏸ Стоп", command=self.stop_scan, 
                                     state="disabled", style="Danger.TButton", width=15)
        self.stop_button.grid(row=0, column=1, padx=(0, 10), pady=5)
        
        ttk.Button(button_frame, text="💾 Сохранить результат", command=self.save_results,
                  style="Info.TButton", width=20).grid(row=0, column=2, pady=5)
        
    def create_advanced_tab(self):
        # Network Selection - Multiple selection with checkboxes
        network_frame = ttk.LabelFrame(self.tab_advanced, text="Выбор сети (можно выбрать несколько)", padding="15")
        network_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=10, pady=10)
        
        ttk.Label(network_frame, text="Выберите сети для сканирования:", 
                 font=("Arial", 9, "italic")).grid(row=0, column=0, columnspan=3, sticky=tk.W, padx=10, pady=(0, 10))
        
        networks = [
            ("Ethereum (ETH)", self.network_ethereum),
            ("Bitcoin (BTC)", self.network_bitcoin),
            ("Binance Smart Chain (BSC)", self.network_bsc),
            ("Polygon (MATIC)", self.network_polygon),
            ("Fantom (FTM)", self.network_fantom),
            ("Avalanche (AVAX)", self.network_avalanche),
            ("MoonRiver (MOVR)", self.network_moonriver),
            ("MoonBeam (GLMR)", self.network_moonbeam),
            ("Cronos (CRO)", self.network_cronos)
        ]
        
        for i, (text, var) in enumerate(networks):
            ttk.Checkbutton(network_frame, text=text, variable=var).grid(
                          row=(i//3)+1, column=i%3, sticky=tk.W, padx=10, pady=5)
        
        # Scan Settings
        settings_frame = ttk.LabelFrame(self.tab_advanced, text="Настройки сканирования", padding="15")
        settings_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), padx=10, pady=10)
        
        # Thread count
        ttk.Label(settings_frame, text="Количество потоков:").grid(row=0, column=0, sticky=tk.W, padx=10, pady=5)
        self.threads_var = tk.IntVar(value=4)
        ttk.Spinbox(settings_frame, from_=1, to=16, textvariable=self.threads_var, 
                   width=10).grid(row=0, column=1, sticky=tk.W, pady=5)
        
        # Delay
        ttk.Label(settings_frame, text="Задержка (мс):").grid(row=1, column=0, sticky=tk.W, padx=10, pady=5)
        self.delay_var = tk.IntVar(value=100)
        ttk.Spinbox(settings_frame, from_=0, to=1000, textvariable=self.delay_var, 
                   width=10).grid(row=1, column=1, sticky=tk.W, pady=5)
        
        # Timeout
        ttk.Label(settings_frame, text="Таймаут (сек):").grid(row=2, column=0, sticky=tk.W, padx=10, pady=5)
        self.timeout_var = tk.IntVar(value=30)
        ttk.Spinbox(settings_frame, from_=5, to=300, textvariable=self.timeout_var, 
                   width=10).grid(row=2, column=1, sticky=tk.W, pady=5)
        
        # Checkboxes
        self.verbose_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(settings_frame, text="Подробный вывод", 
                       variable=self.verbose_var).grid(row=3, column=0, sticky=tk.W, padx=10, pady=5)
        
        self.save_found_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(settings_frame, text="Сохранять только найденные", 
                       variable=self.save_found_var).grid(row=4, column=0, sticky=tk.W, padx=10, pady=5)
        
    def create_statistics_panel(self, parent):
        # Statistics labels with БОЛЬШИМИ шрифтами (x4)
        stats = [
            ("📁 Загружено:", self.loaded_count, "#2196F3"),
            ("✅ Проверено:", self.verified_count, "#4CAF50"),
            ("🎯 Найдено:", self.found_count, "#FF9800"),
            ("⏳ Осталось:", self.remaining_count, "#9C27B0"),
            ("🚀 Скорость:", self.speed_var, "#F44336"),
            ("⏱️ Время работы:", self.elapsed_time_var, "#607D8B")
        ]
        
        for i, (label_text, variable, color) in enumerate(stats):
            # Увеличенный шрифт: 11 -> 44 (x4)
            label = ttk.Label(parent, text=label_text, font=("Arial", 44, "bold"))
            label.grid(row=i, column=0, sticky=tk.W, padx=(0, 40), pady=20)
            
            if isinstance(variable, tk.StringVar):
                value_label = ttk.Label(parent, textvariable=variable, font=("Arial", 44))
            else:
                value_label = ttk.Label(parent, textvariable=variable, font=("Arial", 44, "bold"))
            
            value_label.grid(row=i, column=1, sticky=tk.W, pady=20)
            
        # Progress percentage - тоже увеличен
        self.progress_percent = ttk.Label(parent, text="0%", font=("Arial", 48, "bold"))
        self.progress_percent.grid(row=len(stats), column=0, columnspan=2, pady=20)
        
    def create_results_panel(self, parent):
        # Filter frame
        filter_frame = ttk.Frame(parent)
        filter_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 5))
        
        ttk.Label(filter_frame, text="Фильтр:").grid(row=0, column=0, padx=(0, 5))
        self.filter_var = tk.StringVar()
        self.filter_var.trace('w', self.apply_filter)
        filter_entry = ttk.Entry(filter_frame, textvariable=self.filter_var, width=30)
        filter_entry.grid(row=0, column=1, padx=(0, 10))
        
        ttk.Button(filter_frame, text="Очистить фильтр", command=lambda: self.filter_var.set("")).grid(row=0, column=2)
        
        # Treeview for results
        columns = ("№", "Тип", "Значение", "Сеть", "Статус", "Баланс", "Время")
        self.results_tree = ttk.Treeview(parent, columns=columns, show="headings", height=12)
        
        # Configure columns
        column_widths = [40, 120, 300, 100, 100, 100, 100]
        for i, col in enumerate(columns):
            self.results_tree.heading(col, text=col)
            self.results_tree.column(col, width=column_widths[i])
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(parent, orient="vertical", command=self.results_tree.yview)
        h_scrollbar = ttk.Scrollbar(parent, orient="horizontal", command=self.results_tree.xview)
        self.results_tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Grid layout
        self.results_tree.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        v_scrollbar.grid(row=1, column=1, sticky=(tk.N, tk.S))
        h_scrollbar.grid(row=2, column=0, sticky=(tk.W, tk.E))
        
        parent.columnconfigure(0, weight=1)
        parent.rowconfigure(1, weight=1)
        
        # Context menu
        self.create_context_menu()
        
    def create_context_menu(self):
        self.context_menu = tk.Menu(self.root, tearoff=0)
        self.context_menu.add_command(label="Копировать значение", command=self.copy_value)
        self.context_menu.add_command(label="Копировать строку", command=self.copy_row)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="Удалить запись", command=self.delete_row)
        
        self.results_tree.bind("<Button-3>", self.show_context_menu)
        
    def show_context_menu(self, event):
        try:
            self.results_tree.selection_set(self.results_tree.identify_row(event.y))
            self.context_menu.post(event.x_root, event.y_root)
        finally:
            self.context_menu.grab_release()
            
    def copy_value(self):
        selection = self.results_tree.selection()
        if selection:
            item = self.results_tree.item(selection[0])
            value = item['values'][2]  # Value column
            self.root.clipboard_clear()
            self.root.clipboard_append(value)
            self.status_var.set("Скопировано в буфер обмена")
            
    def copy_row(self):
        selection = self.results_tree.selection()
        if selection:
            item = self.results_tree.item(selection[0])
            row_text = "\t".join(str(v) for v in item['values'])
            self.root.clipboard_clear()
            self.root.clipboard_append(row_text)
            self.status_var.set("Строка скопирована в буфер обмена")
            
    def delete_row(self):
        selection = self.results_tree.selection()
        if selection:
            self.results_tree.delete(selection[0])
    
    def apply_filter(self, *args):
        """Apply filter to results tree"""
        filter_text = self.filter_var.get().lower()
        
        # If filter is empty, show all items
        if not filter_text:
            for item in self.results_tree.get_children():
                self.results_tree.reattach(item, '', 'end')
            return
        
        # Hide items that don't match filter
        for item in self.results_tree.get_children():
            values = self.results_tree.item(item)['values']
            # Search in all columns
            match = any(filter_text in str(val).lower() for val in values)
            
            if not match:
                self.results_tree.detach(item)
            else:
                self.results_tree.reattach(item, '', 'end')
            
    # Drag-and-drop functionality disabled (requires tkinterdnd2)
    # Uncomment and install tkinterdnd2 to enable:
    # pip install tkinterdnd2
    #
    # def on_file_drop(self, event):
    #     """Handle file drag-and-drop"""
    #     try:
    #         files = self.root.tk.splitlist(event.data)
    #         if files:
    #             filename = files[0]
    #             if os.path.isfile(filename):
    #                 self.selected_file = filename
    #                 self.file_label.config(text=os.path.basename(filename))
    #                 self.status_var.set(f"Файл добавлен: {os.path.basename(filename)}")
    #             elif os.path.isdir(filename):
    #                 self.selected_folder = filename
    #                 self.folder_label.config(text=os.path.basename(filename))
    #                 self.status_var.set(f"Папка добавлена: {os.path.basename(filename)}")
    #     except Exception as e:
    #         print(f"Ошибка drag-and-drop: {e}")
    
    def select_file(self):
        filename = filedialog.askopenfilename(
            title="Выберите файл",
            filetypes=[
                ("Текстовые файлы", "*.txt"),
                ("CSV файлы", "*.csv"),
                ("JSON файлы", "*.json"),
                ("HTML файлы", "*.html;*.htm"),
                ("EML файлы", "*.eml"),
                ("Все файлы", "*.*")
            ]
        )
        if filename:
            self.selected_file = filename
            self.file_label.config(text=os.path.basename(filename))
            self.status_var.set(f"Выбран файл: {os.path.basename(filename)}")
            
    def select_folder(self):
        foldername = filedialog.askdirectory(title="Выберите папку")
        if foldername:
            self.selected_folder = foldername
            self.folder_label.config(text=os.path.basename(foldername))
            self.status_var.set(f"Выбрана папка: {os.path.basename(foldername)}")
            
    # process_update_queue теперь в StatisticsManager
    # Метод автоматически запускается при инициализации stats
    
    def start_scan(self):
        if not self.selected_file and not self.selected_folder:
            messagebox.showwarning("Предупреждение", "Пожалуйста, выберите файл или папку для сканирования")
            return
            
        self.is_scanning = True
        self.start_button.config(state="disabled")
        self.stop_button.config(state="normal")
        self.status_var.set("Сканирование начато...")
        self.start_time = time.time()
        
        # Clear previous results
        self.clear_results()
        
        # Start scanning in separate thread
        self.scan_thread = threading.Thread(target=self.perform_scan)
        self.scan_thread.daemon = True
        self.scan_thread.start()
        
    def stop_scan(self):
        self.is_scanning = False
        self.start_button.config(state="normal")
        self.stop_button.config(state="disabled")
        self.status_var.set("Сканирование остановлено")
        
    def perform_scan(self):
        print("=" * 60)
        print("🚀 НАЧАЛО СКАНИРОВАНИЯ")
        print("=" * 60)
        
        try:
            # Get selected scan types
            selected_types = self.get_selected_scan_types()
            print(f"📋 Выбранные типы: {selected_types}")
            
            if not selected_types:
                print("❌ Типы сканирования не выбраны!")
                messagebox.showwarning("Предупреждение", "Выберите хотя бы один тип сканирования!")
                self.is_scanning = False
                self.start_button.config(state="normal")
                self.stop_button.config(state="disabled")
                return
            
            # Get selected networks
            selected_networks = self.get_selected_networks()
            print(f"🌐 Выбранные сети: {selected_networks}")
            
            if not selected_networks:
                print("❌ Сети не выбраны!")
                messagebox.showwarning("Предупреждение", "Выберите хотя бы одну сеть!")
                self.is_scanning = False
                self.start_button.config(state="normal")
                self.stop_button.config(state="disabled")
                return
            
            # Get data from file or folder
            data_list = self.get_data_to_scan()
            total_items = len(data_list)
            
            print(f"📊 Загружено данных: {total_items}")
            
            if total_items == 0:
                self.status_var.set("Нет данных для сканирования")
                messagebox.showwarning("Предупреждение", "Нет данных для сканирования в выбранном файле/папке")
                return
                
            # Используем StatisticsManager для начала сканирования
            self.stats.start_scan(total_items)
            print(f"✅ StatisticsManager: сканирование начато")
            
            # Real scanning process - ONLY REAL VALIDATION
            print(f"🔍 Начинаем сканирование {total_items} элементов...")
            
            # Локальные счетчики для потока
            found_counter = 0
            verified_counter = 0
            
            for i, data in enumerate(data_list):
                if not self.is_scanning:
                    break
                
                # Debug output every 10 items
                if (i + 1) % 10 == 0:
                    print(f"⏳ Обработано: {i + 1}/{total_items}")
                    
                # Processing delay (optional, can be set to 0)
                if self.delay_var.get() > 0:
                    time.sleep(self.delay_var.get() / 1000.0)
                
                # Try validation for each selected scan type and network
                is_valid = False
                matched_type = None
                matched_network = None
                
                for scan_type in selected_types:
                    for network in selected_networks:
                        valid, format_type = self.crypto_patterns.validate(
                            data, network, scan_type
                        )
                        if valid:
                            is_valid = True
                            matched_type = scan_type
                            matched_network = network
                            print(f"✓ НАЙДЕНО: {scan_type} ({network}) - {data[:60]}")
                            break
                    if is_valid:
                        break
                
                if not is_valid and self.verbose_var.get():
                    print(f"✗ Не найдено: {data[:60]}")
                
                # Используем StatisticsManager для обновления прогресса
                self.stats.update_progress(i + 1, total_items, is_valid)
                
                # Only add valid results or if verbose mode is on
                if is_valid:
                    balance = self.check_balance(data, matched_network)
                    self.add_result_to_tree(i+1, data, matched_type, matched_network, "Действительный", balance)
                elif self.verbose_var.get():
                    # Only show invalid results if verbose mode is enabled
                    self.add_result_to_tree(i+1, data, selected_types[0], selected_networks[0], "Недействительный", "0")
                    
            if self.is_scanning:
                # Завершаем сканирование через StatisticsManager
                self.stats.finish_scan(total_items)
                
                # Save to history
                history_entry = {
                    'date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'source': self.selected_file or self.selected_folder,
                    'found': self.stats.local_found,
                    'total': total_items
                }
                self.scan_history.append(history_entry)
                
                messagebox.showinfo("Завершено", f"Сканирование завершено! Найдено: {self.stats.local_found} действительных объектов из {total_items}")
                
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при сканировании: {str(e)}")
            self.status_var.set(f"Ошибка: {str(e)}")
            
        finally:
            self.is_scanning = False
            self.start_button.config(state="normal")
            self.stop_button.config(state="disabled")
            
    def get_data_to_scan(self):
        """Универсальный сбор данных из файлов любого формата (txt, csv, json, html, 
        eml) с использованием всех паттернов CryptoPatterns"""
        
        def extract_text_from_html(html):
            if not BS4_AVAILABLE:
                print("⚠️ BeautifulSoup4 недоступен, пропускаем HTML парсинг")
                return html  # Возвращаем сырой HTML
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(html, "html.parser")
            return soup.get_text(separator=' ')

        def extract_text_from_eml(filepath):
            if not EMAIL_AVAILABLE:
                print("⚠️ email модуль недоступен, пропускаем EML файл")
                return ""
            import email
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                msg = email.message_from_file(f)
                text = ""
                for part in msg.walk():
                    if part.get_content_type() == "text/plain":
                        try:
                            text += part.get_payload(decode=True).decode(part.get_content_charset() or 'utf-8', errors='ignore')
                        except Exception:
                            continue
                    elif part.get_content_type() == "text/html":
                        try:
                            html = part.get_payload(decode=True).decode(part.get_content_charset() or 'utf-8', errors='ignore')
                            text += extract_text_from_html(html)
                        except Exception:
                            continue
                return text

        data_set = set()
        files = []

        print(f"📂 Выбранный файл: {self.selected_file}")
        print(f"📁 Выбранная папка: {self.selected_folder}")

        # Собираем все файлы для сканирования
        if self.selected_file and os.path.exists(self.selected_file):
            files.append(self.selected_file)
            print(f"✅ Добавлен файл: {self.selected_file}")
        elif self.selected_folder and os.path.exists(self.selected_folder):
            print(f"🔍 Сканируем папку: {self.selected_folder}")
            for root, dirs, fs in os.walk(self.selected_folder):
                for file in fs:
                    if file.endswith(('.txt', '.csv', '.json', '.eml', '.html', '.htm')):
                        files.append(os.path.join(root, file))

        print(f"📋 Всего файлов для обработки: {len(files)}")
        
        for file_path in files:
            ext = os.path.splitext(file_path)[1].lower()
            print(f"📄 Обрабатываем: {os.path.basename(file_path)} ({ext})")
            try:
                if ext == '.eml':
                    text = extract_text_from_eml(file_path)
                    candidates = re.findall(r'\S+', text)
                    for candidate in candidates:
                        if self.crypto_patterns.validate_any(candidate):
                            data_set.add(candidate)
                elif ext in ('.html', '.htm'):
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        html = f.read()
                    text = extract_text_from_html(html)
                    candidates = re.findall(r'\S+', text)
                    for candidate in candidates:
                        if self.crypto_patterns.validate_any(candidate):
                            data_set.add(candidate)
                elif ext == '.csv':
                    # Специальная обработка CSV
                    try:
                        import csv
                        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            reader = csv.reader(f)
                            row_count = 0
                            for row in reader:
                                row_count += 1
                                for cell in row:
                                    if cell and len(cell.strip()) > 0:
                                        if self.crypto_patterns.validate_any(cell.strip()):
                                            data_set.add(cell.strip())
                            print(f"  ✅ CSV обработан, строк: {row_count}")
                    except Exception as e:
                        print(f"  ⚠️ Ошибка CSV, читаем как текст: {e}")
                        # Fallback to text reading
                        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read()
                            candidates = re.findall(r'\S+', content)
                            for candidate in candidates:
                                if self.crypto_patterns.validate_any(candidate):
                                    data_set.add(candidate)
                elif ext == '.json':
                    # Специальная обработка JSON
                    try:
                        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            data = json.load(f)
                        
                        # Рекурсивно ищем строки в JSON
                        def extract_strings(obj, strings=None):
                            if strings is None:
                                strings = []
                            if isinstance(obj, str):
                                strings.append(obj)
                            elif isinstance(obj, dict):
                                for value in obj.values():
                                    extract_strings(value, strings)
                            elif isinstance(obj, list):
                                for item in obj:
                                    extract_strings(item, strings)
                            return strings
                        
                        strings = extract_strings(data)
                        print(f"  ✅ JSON распарсен, найдено строк: {len(strings)}")
                        
                        valid_count = 0
                        for s in strings:
                            if isinstance(s, str) and len(s.strip()) > 0:
                                if self.crypto_patterns.validate_any(s.strip()):
                                    data_set.add(s.strip())
                                    valid_count += 1
                        print(f"  ✅ Валидных данных: {valid_count}")
                    except Exception as e:
                        print(f"  ⚠️ Ошибка JSON, читаем как текст: {e}")
                        # Fallback to text reading
                        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read()
                            candidates = re.findall(r'\S+', content)
                            for candidate in candidates:
                                if self.crypto_patterns.validate_any(candidate):
                                    data_set.add(candidate)
                else:
                    # Для txt и других текстовых файлов
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                        
                        # Ищем кандидатов
                        candidates = re.findall(r'\S+', content)
                        print(f"  🔍 Найдено кандидатов: {len(candidates)}")
                        
                        valid_count = 0
                        for candidate in candidates:
                            if self.crypto_patterns.validate_any(candidate):
                                data_set.add(candidate)
                                valid_count += 1
                        
                        print(f"  ✅ Валидных данных: {valid_count}")
            except Exception as e:
                print(f"❌ Ошибка при обработке {file_path}: {e}")

        print(f"\n📊 ИТОГО найдено уникальных данных: {len(data_set)}")
        print("=" * 60)
        
        return list(data_set)
        
    def get_selected_scan_types(self):
        """Get list of selected scan types"""
        types = []
        if self.scan_type_private_key.get():
            types.append("private_key")
        if self.scan_type_address.get():
            types.append("address")
        if self.scan_type_public_key.get():
            types.append("public_key")
        if self.scan_type_mnemonic.get():
            types.append("mnemonic")
        return types
    
    def get_selected_networks(self):
        """Get list of selected networks"""
        networks = []
        if self.network_ethereum.get():
            networks.append("ethereum")
        if self.network_bitcoin.get():
            networks.append("bitcoin")
        if self.network_bsc.get():
            networks.append("bsc")
        if self.network_polygon.get():
            networks.append("polygon")
        if self.network_fantom.get():
            networks.append("fantom")
        if self.network_avalanche.get():
            networks.append("avalanche")
        if self.network_moonriver.get():
            networks.append("moonriver")
        if self.network_moonbeam.get():
            networks.append("moonbeam")
        if self.network_cronos.get():
            networks.append("cronos")
        return networks
    
    def add_result_to_tree(self, index, value, scan_type, network, status, balance):
        """Add result to the treeview - REAL DATA ONLY"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        scan_type_text = {
            "private_key": "Приватный ключ",
            "address": "Адрес",
            "public_key": "Публичный ключ",
            "mnemonic": "Мнемоника"
        }.get(scan_type, "Неизвестный")
        
        network_text = network.upper()
        
        if status == "Действительный":
            tags = ('valid',)
        else:
            tags = ('invalid',)
            
        self.results_tree.insert("", "end", values=(
            index, scan_type_text, value[:50] + "..." if len(value) > 50 else value,
            network_text, status, balance, timestamp
        ), tags=tags)
        
        # Configure tags for coloring
        self.results_tree.tag_configure('valid', background='#d4edda', foreground='#155724')
        self.results_tree.tag_configure('invalid', background='#f8d7da', foreground='#721c24')
    
    def check_balance(self, address, network):
        """Check balance using balance_checker module - REAL API CALLS"""
        try:
            from balance_checker import BalanceChecker
            
            checker = BalanceChecker()
            result = checker.check_balance(address, network)
            
            if result.get('success'):
                return result.get('formatted', '0')
            else:
                # Если ошибка, просто возвращаем 0
                return "0"
                
        except ImportError:
            # Если модуль balance_checker не найден
            print("⚠️ balance_checker.py не найден! Создайте файл.")
            return "0"
        except Exception as e:
            print(f"Ошибка проверки баланса: {e}")
            return "0"
        
        network_text = network.upper()
        
        if status == "Действительный":
            tags = ('valid',)
        else:
            tags = ('invalid',)
            
        self.results_tree.insert("", "end", values=(
            index, scan_type_text, value[:50] + "..." if len(value) > 50 else value,
            network_text, status, balance, timestamp
        ), tags=tags)
        
        # Configure tags for coloring
        self.results_tree.tag_configure('valid', background='#c8e6c9')
        self.results_tree.tag_configure('invalid', background='#ffcdd2')
    
    def add_result(self, index, value, status, balance):
        """Legacy method - redirects to add_result_to_tree"""
        selected_types = self.get_selected_scan_types()
        selected_networks = self.get_selected_networks()
        scan_type = selected_types[0] if selected_types else "private_key"
        network = selected_networks[0] if selected_networks else "ethereum"
        self.add_result_to_tree(index, value, scan_type, network, status, balance)
        
    def check_balance(self, address, network):
        """Real balance checking using blockchain APIs - ИСПРАВЛЕНО"""
        try:
            # Импортируем модуль проверки баланса
            from balance_checker import BalanceChecker
            
            checker = BalanceChecker()
            result = checker.check_balance(address, network)
            
            if result['success']:
                return result['formatted']
            else:
                # Если ошибка, просто возвращаем 0
                return "0"
                
        except ImportError:
            # Если модуль balance_checker не найден
            print("⚠️ balance_checker.py не найден! Создайте файл.")
            return "0"
        except Exception as e:
            print(f"Ошибка проверки баланса: {e}")
            return "0"
        
    def clear_results(self):
        """Clear all results"""
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
            
        # Reset statistics
        self.loaded_count.set(0)
        self.verified_count.set(0)
        self.found_count.set(0)
        self.remaining_count.set(0)
        self.progress_var.set(0)
        self.progress_percent.config(text="0%")
        
    def save_results(self):
        """Save results to file - Default location: Desktop/криpta"""
        if not self.results_tree.get_children():
            messagebox.showwarning("Предупреждение", "Нет результатов для сохранения")
            return
        
        # Set default save location to Desktop/криpta
        desktop = Path.home() / "Desktop"
        kripta_folder = desktop / "криpta"
        
        # Create folder if it doesn't exist
        try:
            kripta_folder.mkdir(parents=True, exist_ok=True)
        except:
            # If Desktop doesn't exist or can't create folder, use home directory
            kripta_folder = Path.home() / "криpta"
            kripta_folder.mkdir(parents=True, exist_ok=True)
        
        # Generate default filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        default_filename = kripta_folder / f"scan_results_{timestamp}.json"
        
        filename = filedialog.asksaveasfilename(
            title="Сохранить результаты (по умолчанию: Desktop/криpta)",
            initialdir=str(kripta_folder),
            initialfile=default_filename.name,
            defaultextension=".json",
            filetypes=[
                ("JSON файлы", "*.json"),
                ("Excel файлы", "*.xlsx"),
                ("CSV файлы", "*.csv"),
                ("Текстовые файлы", "*.txt"),
                ("Все файлы", "*.*")
            ]
        )
        
        if filename:
            try:
                results = []
                for child in self.results_tree.get_children():
                    values = self.results_tree.item(child)['values']
                    results.append({
                        "index": values[0],
                        "type": values[1],
                        "value": values[2],
                        "network": values[3],
                        "status": values[4],
                        "balance": values[5],
                        "timestamp": values[6]
                    })
                
                if filename.endswith('.json'):
                    with open(filename, 'w', encoding='utf-8') as f:
                        json.dump(results, f, ensure_ascii=False, indent=2)
                elif filename.endswith('.xlsx'):
                    # Excel export
                    if not EXCEL_AVAILABLE:
                        messagebox.showerror("Ошибка", "openpyxl не установлен!\nУстановите: pip install openpyxl")
                        return
                    self._export_to_excel(filename, results)
                elif filename.endswith('.csv'):
                    with open(filename, 'w', newline='', encoding='utf-8') as f:
                        if results:
                            writer = csv.DictWriter(f, fieldnames=results[0].keys())
                            writer.writeheader()
                            writer.writerows(results)
                else:
                    with open(filename, 'w', encoding='utf-8') as f:
                        for result in results:
                            f.write(f"{result['index']}. {result['type']}: {result['value']} - {result['status']} ({result['network']}, {result['balance']}) [{result['timestamp']}]\n")
                
                self.status_var.set(f"Результаты сохранены: {os.path.basename(filename)}")
                messagebox.showinfo("Успех", "Результаты успешно сохранены!")
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка при сохранении: {str(e)}")
                
    def _export_to_excel(self, filename, results):
        """Export results to Excel with formatting"""
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
        
        wb = Workbook()
        ws = wb.active
        ws.title = "Scan Results"
        
        # Headers
        headers = ["№", "Тип", "Значение", "Сеть", "Статус", "Баланс", "Время"]
        ws.append(headers)
        
        # Style headers
        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF", size=12)
        
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center")
        
        # Add data
        for result in results:
            ws.append([
                result['index'],
                result['type'],
                result['value'],
                result['network'],
                result['status'],
                result['balance'],
                result['timestamp']
            ])
        
        # Style data rows
        for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
            status_cell = row[4]  # Status column
            if status_cell.value == "Действительный":
                fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
                font = Font(color="006100")
            else:
                fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
                font = Font(color="9C0006")
            
            for cell in row:
                cell.fill = fill
                cell.font = font
                cell.alignment = Alignment(horizontal="left", vertical="center")
        
        # Adjust column widths
        column_widths = [8, 20, 50, 15, 18, 20, 12]
        for i, width in enumerate(column_widths, 1):
            ws.column_dimensions[chr(64 + i)].width = width
        
        # Add borders
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        for row in ws.iter_rows(min_row=1, max_row=ws.max_row):
            for cell in row:
                cell.border = thin_border
        
        # Save
        wb.save(filename)
    
    def export_results(self):
        """Export results with more options"""
        self.save_results()
        
    def new_project(self):
        """Create new project"""
        if messagebox.askyesno("Новый проект", "Сохранить текущий проект перед созданием нового?"):
            self.save_results()
            
        self.clear_results()
        self.selected_file = ""
        self.selected_folder = ""
        self.file_label.config(text="Файл не выбран")
        self.folder_label.config(text="Папка не выбрана")
        self.status_var.set("Новый проект создан")
        
    def open_project(self):
        """Open existing project"""
        filename = filedialog.askopenfilename(
            title="Открыть проект",
            filetypes=[("JSON файлы", "*.json"), ("Все файлы", "*.*")]
        )
        
        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    project_data = json.load(f)
                    
                # Load settings
                if 'settings' in project_data:
                    settings = project_data['settings']
                    # Load scan type checkboxes
                    self.scan_type_private_key.set(settings.get('scan_type_private_key', True))
                    self.scan_type_address.set(settings.get('scan_type_address', False))
                    self.scan_type_public_key.set(settings.get('scan_type_public_key', False))
                    self.scan_type_mnemonic.set(settings.get('scan_type_mnemonic', False))
                    
                    # Load network checkboxes
                    self.network_ethereum.set(settings.get('network_ethereum', True))
                    self.network_bitcoin.set(settings.get('network_bitcoin', False))
                    self.network_bsc.set(settings.get('network_bsc', False))
                    self.network_polygon.set(settings.get('network_polygon', False))
                    self.network_fantom.set(settings.get('network_fantom', False))
                    self.network_avalanche.set(settings.get('network_avalanche', False))
                    self.network_moonriver.set(settings.get('network_moonriver', False))
                    self.network_moonbeam.set(settings.get('network_moonbeam', False))
                    self.network_cronos.set(settings.get('network_cronos', False))
                    
                    self.threads_var.set(settings.get('threads', 4))
                    self.delay_var.set(settings.get('delay', 100))
                    
                # Load results
                self.clear_results()
                if 'results' in project_data:
                    for result in project_data['results']:
                        self.results_tree.insert("", "end", values=(
                            result.get('index', ''),
                            result.get('type', ''),
                            result.get('value', ''),
                            result.get('network', ''),
                            result.get('status', ''),
                            result.get('balance', ''),
                            result.get('timestamp', '')
                        ))
                        
                self.status_var.set(f"Проект загружен: {os.path.basename(filename)}")
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка при загрузке проекта: {str(e)}")
                
    def show_settings(self):
        """Show settings dialog"""
        settings_window = tk.Toplevel(self.root)
        settings_window.title("Настройки")
        settings_window.geometry("400x300")
        settings_window.resizable(False, False)
        
        # Make it modal
        settings_window.transient(self.root)
        settings_window.grab_set()
        
        # Settings frame
        frame = ttk.Frame(settings_window, padding="20")
        frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Auto-save
        ttk.Label(frame, text="Автосохранение каждые (мин):").grid(row=0, column=0, sticky=tk.W, pady=5)
        autosave_var = tk.IntVar(value=5)
        ttk.Spinbox(frame, from_=1, to=60, textvariable=autosave_var, width=10).grid(row=0, column=1, pady=5)
        
        # Max results
        ttk.Label(frame, text="Макс. результатов в таблице:").grid(row=1, column=0, sticky=tk.W, pady=5)
        max_results_var = tk.IntVar(value=1000)
        ttk.Spinbox(frame, from_=100, to=10000, textvariable=max_results_var, width=10).grid(row=1, column=1, pady=5)
        
        # Buttons
        button_frame = ttk.Frame(frame)
        button_frame.grid(row=2, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="Сохранить", command=settings_window.destroy).grid(row=0, column=0, padx=5)
        ttk.Button(button_frame, text="Отмена", command=settings_window.destroy).grid(row=0, column=1, padx=5)
        
    def show_help(self):
        """Show help dialog"""
        help_text = """Crypto Scanner Pro - Инструкция

1. Выбор источника данных:
   - Файл: выберите файл с данными для сканирования
   - Папка: выберите папку с файлами данных

2. Тип сканирования:
   - Приватный ключ: проверка приватных ключей
   - Адрес: проверка адресов кошельков
   - Публичный ключ: проверка публичных ключей
   - Мнемоника: проверка мнемонических фраз

3. Настройки сети:
   - Выберите нужную блокчейн сеть
   - Настройте количество потоков и задержку

4. Управление:
   - Старт: начать сканирование
   - Стоп: остановить сканирование
   - Сохранить результат: сохранить найденные данные

5. Горячие клавиши:
   - Ctrl+N: новый проект
   - Ctrl+O: открыть проект
   - Ctrl+E: экспорт результатов
   - Ctrl+Q: выход

Поддерживаемые форматы файлов: .txt, .csv, .json, .html, .htm, .eml

Особенности форматов:
• TXT - простой текст, построчное сканирование
• CSV - таблицы, обработка каждой ячейки
• JSON - структурированные данные, рекурсивный поиск
• HTML/HTM - веб-страницы, извлечение текста
• EML - email файлы, обработка вложений и HTML"""
        
        messagebox.showinfo("Инструкция", help_text)
        
    def show_history(self):
        """Show scan history"""
        history_window = tk.Toplevel(self.root)
        history_window.title("История сканирований")
        history_window.geometry("800x400")
        
        # Create treeview for history
        columns = ("Дата", "Файл/Папка", "Найдено", "Всего проверено")
        history_tree = ttk.Treeview(history_window, columns=columns, show="headings")
        
        for col in columns:
            history_tree.heading(col, text=col)
            history_tree.column(col, width=200)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(history_window, orient="vertical", command=history_tree.yview)
        history_tree.configure(yscrollcommand=scrollbar.set)
        
        # Pack
        history_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Load history
        for entry in self.scan_history:
            history_tree.insert("", "end", values=(
                entry.get('date', ''),
                entry.get('source', ''),
                entry.get('found', 0),
                entry.get('total', 0)
            ))
        
        if not self.scan_history:
            ttk.Label(history_window, text="История пуста", font=("Arial", 12)).pack(pady=20)
    
    def show_statistics(self):
        """Show detailed statistics"""
        stats_window = tk.Toplevel(self.root)
        stats_window.title("Статистика")
        stats_window.geometry("600x400")
        
        stats_frame = ttk.Frame(stats_window, padding="20")
        stats_frame.pack(fill="both", expand=True)
        
        # Calculate statistics
        total_scans = len(self.scan_history)
        total_found = sum(entry.get('found', 0) for entry in self.scan_history)
        total_checked = sum(entry.get('total', 0) for entry in self.scan_history)
        
        stats_text = f"""
📊 Общая статистика:

🔍 Всего сканирований: {total_scans}
✅ Всего найдено: {total_found}
📋 Всего проверено: {total_checked}
📈 Процент успеха: {(total_found/total_checked*100) if total_checked > 0 else 0:.2f}%

🎯 Текущая сессия:
• Загружено: {self.loaded_count.get()}
• Проверено: {self.verified_count.get()}
• Найдено: {self.found_count.get()}
• Осталось: {self.remaining_count.get()}
        """
        
        ttk.Label(stats_frame, text=stats_text, font=("Arial", 11), justify="left").pack()
    
    def show_about(self):
        """Show about dialog"""
        about_text = """Crypto Scanner Pro v2.1

GUI интерфейс для проекта parnj
https://github.com/kolokolgf09-source/parnj

Возможности:
• Поддержка 9 криптовалютных сетей
• Сканирование различных типов данных
• Статистика в реальном времени
• Экспорт результатов в JSON/CSV/TXT/XLSX
• Многопоточная обработка
• Drag-and-drop поддержка
• Фильтрация результатов
• История сканирований
• Русскоязычный интерфейс

Разработано с использованием Python и Tkinter
© 2024 Все права защищены"""
        
        messagebox.showinfo("О программе", about_text)
        
    def update_time(self):
        """Update time display"""
        current_time = datetime.now().strftime("%H:%M:%S")
        self.time_var.set(f"Время: {current_time}")
        
        # Update elapsed time if scanning
        if self.is_scanning and self.start_time:
            elapsed = int(time.time() - self.start_time)
            hours = elapsed // 3600
            minutes = (elapsed % 3600) // 60
            seconds = elapsed % 60
            elapsed_str = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
            
            # Update elapsed time label in statistics
            for widget in self.root.winfo_children():
                if isinstance(widget, ttk.Frame):
                    for child in widget.winfo_children():
                        if isinstance(child, ttk.LabelFrame) and "Статистика" in child.winfo_name():
                            for label in child.winfo_children():
                                if isinstance(label, ttk.Label) and "Время работы" in label.cget("text"):
                                    label.config(text=f"⏱️ Время работы: {elapsed_str}")
                                    break
                            break
                    break
        
        self.root.after(1000, self.update_time)
        
    def load_settings(self):
        """Load saved settings"""
        settings_file = "scanner_settings.json"
        if os.path.exists(settings_file):
            try:
                with open(settings_file, 'r', encoding='utf-8') as f:
                    settings = json.load(f)
                    
                # Load scan type checkboxes
                self.scan_type_private_key.set(settings.get('scan_type_private_key', True))
                self.scan_type_address.set(settings.get('scan_type_address', False))
                self.scan_type_public_key.set(settings.get('scan_type_public_key', False))
                self.scan_type_mnemonic.set(settings.get('scan_type_mnemonic', False))
                
                # Load network checkboxes
                self.network_ethereum.set(settings.get('network_ethereum', True))
                self.network_bitcoin.set(settings.get('network_bitcoin', False))
                self.network_bsc.set(settings.get('network_bsc', False))
                self.network_polygon.set(settings.get('network_polygon', False))
                self.network_fantom.set(settings.get('network_fantom', False))
                self.network_avalanche.set(settings.get('network_avalanche', False))
                self.network_moonriver.set(settings.get('network_moonriver', False))
                self.network_moonbeam.set(settings.get('network_moonbeam', False))
                self.network_cronos.set(settings.get('network_cronos', False))
                
                self.threads_var.set(settings.get('threads', 4))
                self.delay_var.set(settings.get('delay', 100))
                self.timeout_var.set(settings.get('timeout', 30))
                self.verbose_var.set(settings.get('verbose', True))
                self.save_found_var.set(settings.get('save_found_only', True))
                
            except Exception as e:
                print(f"Error loading settings: {e}")
                
    def save_settings(self):
        """Save current settings"""
        settings = {
            'scan_type_private_key': self.scan_type_private_key.get(),
            'scan_type_address': self.scan_type_address.get(),
            'scan_type_public_key': self.scan_type_public_key.get(),
            'scan_type_mnemonic': self.scan_type_mnemonic.get(),
            'network_ethereum': self.network_ethereum.get(),
            'network_bitcoin': self.network_bitcoin.get(),
            'network_bsc': self.network_bsc.get(),
            'network_polygon': self.network_polygon.get(),
            'network_fantom': self.network_fantom.get(),
            'network_avalanche': self.network_avalanche.get(),
            'network_moonriver': self.network_moonriver.get(),
            'network_moonbeam': self.network_moonbeam.get(),
            'network_cronos': self.network_cronos.get(),
            'threads': self.threads_var.get(),
            'delay': self.delay_var.get(),
            'timeout': self.timeout_var.get(),
            'verbose': self.verbose_var.get(),
            'save_found_only': self.save_found_var.get()
        }
        
        try:
            with open("scanner_settings.json", 'w', encoding='utf-8') as f:
                json.dump(settings, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Error saving settings: {e}")

def main():
    root = tk.Tk()
    app = CryptoScannerGUI(root)
    
    # Save settings on exit
    def on_closing():
        app.save_settings()
        root.destroy()
        
    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()

if __name__ == "__main__":
    main()