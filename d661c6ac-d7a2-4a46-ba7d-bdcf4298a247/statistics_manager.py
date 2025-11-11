"""
Statistics Manager - Модуль для управления статистикой сканирования
Обеспечивает thread-safe обновления GUI через очередь
"""

import tkinter as tk
import queue
import time


class StatisticsManager:
    """Менеджер статистики с thread-safe обновлениями"""
    
    def __init__(self, root):
        self.root = root
        self.update_queue = queue.Queue()
        
        # Статистические переменные
        self.loaded_count = tk.IntVar(value=0)
        self.verified_count = tk.IntVar(value=0)
        self.found_count = tk.IntVar(value=0)
        self.remaining_count = tk.IntVar(value=0)
        self.speed_var = tk.StringVar(value="0/сек")
        self.elapsed_time_var = tk.StringVar(value="00:00:00")
        self.progress_var = tk.DoubleVar(value=0.0)
        self.status_var = tk.StringVar(value="Готов к работе")
        
        # Локальные счетчики для потока
        self.local_verified = 0
        self.local_found = 0
        self.start_time = None
        
        # Запускаем обработку очереди
        self.process_queue()
        
        print("✅ StatisticsManager инициализирован")
    
    def reset(self):
        """Сброс всех счетчиков"""
        self.loaded_count.set(0)
        self.verified_count.set(0)
        self.found_count.set(0)
        self.remaining_count.set(0)
        self.speed_var.set("0/сек")
        self.elapsed_time_var.set("00:00:00")
        self.progress_var.set(0.0)
        self.local_verified = 0
        self.local_found = 0
        self.start_time = None
        print("🔄 Статистика сброшена")
    
    def start_scan(self, total_items):
        """Начало сканирования"""
        self.reset()
        self.start_time = time.time()
        self.update_queue.put(("loaded", total_items))
        self.update_queue.put(("remaining", total_items))
        self.update_queue.put(("status", f"Загружено {total_items} элементов"))
        print(f"🚀 Начато сканирование: {total_items} элементов")
    
    def update_progress(self, current, total, is_valid=False):
        """Обновление прогресса (вызывается из потока сканирования)"""
        self.local_verified += 1
        
        if is_valid:
            self.local_found += 1
        
        # Отправляем обновления в очередь
        self.update_queue.put(("verified", self.local_verified))
        self.update_queue.put(("found", self.local_found))
        self.update_queue.put(("remaining", total - current))
        
        # Прогресс
        progress = (current / total * 100) if total > 0 else 0
        self.update_queue.put(("progress", progress))
        
        # Скорость и время
        if self.start_time:
            elapsed = time.time() - self.start_time
            speed = current / elapsed if elapsed > 0 else 0
            self.update_queue.put(("speed", f"{speed:.1f}/сек"))
            
            hours = int(elapsed // 3600)
            minutes = int((elapsed % 3600) // 60)
            seconds = int(elapsed % 60)
            self.update_queue.put(("elapsed", f"{hours:02d}:{minutes:02d}:{seconds:02d}"))
    
    def finish_scan(self, total_items):
        """Завершение сканирования"""
        self.update_queue.put(("status", "Сканирование завершено"))
        print(f"✅ Сканирование завершено: найдено {self.local_found} из {total_items}")
    
    def process_queue(self):
        """Обработка очереди обновлений (вызывается из главного потока)"""
        updates_count = 0
        
        try:
            while True:
                update_type, data = self.update_queue.get_nowait()
                updates_count += 1
                
                if update_type == "loaded":
                    self.loaded_count.set(data)
                elif update_type == "verified":
                    self.verified_count.set(data)
                elif update_type == "found":
                    self.found_count.set(data)
                elif update_type == "remaining":
                    self.remaining_count.set(data)
                elif update_type == "progress":
                    self.progress_var.set(data)
                elif update_type == "speed":
                    self.speed_var.set(data)
                elif update_type == "elapsed":
                    self.elapsed_time_var.set(data)
                elif update_type == "status":
                    self.status_var.set(data)
                    
        except queue.Empty:
            pass
        
        # Отладочный вывод
        if updates_count > 0:
            print(f"[StatManager] Обработано обновлений: {updates_count} | "
                  f"Проверено: {self.verified_count.get()} | "
                  f"Найдено: {self.found_count.get()}")
        
        # Планируем следующую проверку через 50ms (быстрее = плавнее)
        self.root.after(50, self.process_queue)
    
    def get_stats(self):
        """Получить текущую статистику"""
        return {
            'loaded': self.loaded_count.get(),
            'verified': self.verified_count.get(),
            'found': self.found_count.get(),
            'remaining': self.remaining_count.get(),
            'speed': self.speed_var.get(),
            'elapsed': self.elapsed_time_var.get(),
            'progress': self.progress_var.get()
        }


if __name__ == "__main__":
    # Тест модуля
    import threading
    
    root = tk.Tk()
    root.title("Statistics Manager Test")
    
    stats = StatisticsManager(root)
    
    # Создаем тестовые метки
    tk.Label(root, text="Загружено:").grid(row=0, column=0)
    tk.Label(root, textvariable=stats.loaded_count).grid(row=0, column=1)
    
    tk.Label(root, text="Проверено:").grid(row=1, column=0)
    tk.Label(root, textvariable=stats.verified_count).grid(row=1, column=1)
    
    tk.Label(root, text="Найдено:").grid(row=2, column=0)
    tk.Label(root, textvariable=stats.found_count).grid(row=2, column=1)
    
    tk.Label(root, text="Скорость:").grid(row=3, column=0)
    tk.Label(root, textvariable=stats.speed_var).grid(row=3, column=1)
    
    # Тестовое сканирование
    def test_scan():
        total = 100
        stats.start_scan(total)
        
        for i in range(1, total + 1):
            is_valid = (i % 10 == 0)  # Каждый 10-й валидный
            stats.update_progress(i, total, is_valid)
            time.sleep(0.05)  # Имитация работы
        
        stats.finish_scan(total)
    
    # Кнопка запуска теста
    tk.Button(root, text="Тест сканирования", 
              command=lambda: threading.Thread(target=test_scan, daemon=True).start()).grid(row=4, column=0, columnspan=2)
    
    root.mainloop()
