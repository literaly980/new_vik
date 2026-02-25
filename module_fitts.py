import tkinter as tk
from tkinter import messagebox
import time
import random
import json
import math
from datetime import datetime

class FittsModule:
    def __init__(self, root):
        self.root = root
        self.root.title("Работа №2: Закон Фитса")
        self.root.geometry("1100x750")
        self.root.resizable(False, False)
        
        self.results = []
        self.trial_count = 0
        self.max_trials = 15
        self.start_time = None
        self.target_button = None
        
        self.distances = [100, 200, 300, 400]
        self.sizes = [30, 50, 70, 90]
        
        # Цветовая схема
        self.colors = {
            'bg': '#0a0e27',
            'card': '#151a30',
            'accent': '#7b68ee',
            'target': '#ff6b6b',
            'success': '#51cf66',
            'text': '#ffffff'
        }
        
        self.root.configure(bg=self.colors['bg'])
        self.setup_ui()
    
    def setup_ui(self):
        # Заголовок
        header = tk.Frame(self.root, bg=self.colors['bg'], height=120)
        header.pack(fill='x')
        
        tk.Label(header, text="🎯 ЗАКОН ФИТСА",
                font=("Segoe UI", 32, "bold"),
                fg=self.colors['accent'], bg=self.colors['bg']).pack(pady=10)
        
        tk.Label(header, text="t = a + b × log₂(S/D + 1)",
                font=("Segoe UI", 14, "italic"),
                fg='#888888', bg=self.colors['bg']).pack()
        
        tk.Label(header, text="Кликайте по целям как можно быстрее и точнее",
                font=("Segoe UI", 11),
                fg='#aaaaaa', bg=self.colors['bg']).pack(pady=5)
        
        # Статус и прогресс
        status_frame = tk.Frame(self.root, bg=self.colors['card'], height=60)
        status_frame.pack(fill='x', pady=10)
        
        self.status_label = tk.Label(status_frame, text="Попытка 0/15",
                                     font=("Segoe UI", 14, "bold"),
                                     fg=self.colors['text'], bg=self.colors['card'])
        self.status_label.pack(pady=15)
        
        # Рабочая область - canvas
        canvas_frame = tk.Frame(self.root, bg=self.colors['bg'])
        canvas_frame.pack(pady=10)
        
        self.canvas = tk.Canvas(canvas_frame, bg=self.colors['card'],
                               width=1000, height=500,
                               highlightbackground=self.colors['accent'],
                               highlightthickness=3)
        self.canvas.pack()
        
        # Кнопка старта
        self.start_button = tk.Button(self.root, text="▶ НАЧАТЬ ТЕСТ",
                                      command=self.start_test,
                                      font=("Segoe UI", 14, "bold"),
                                      bg=self.colors['accent'], fg='white',
                                      relief='flat', cursor='hand2',
                                      width=20, height=2,
                                      activebackground='#8b7aff')
        self.start_button.pack(pady=15)
    
    def start_test(self):
        self.start_button.config(state="disabled")
        self.results = []
        self.trial_count = 0
        self.show_next_target()
    
    def show_next_target(self):
        if self.trial_count >= self.max_trials:
            self.finish_test()
            return
        
        self.canvas.delete("all")
        
        # Случайные параметры
        distance = random.choice(self.distances)
        size = random.choice(self.sizes)
        
        # Начальная позиция (центр)
        center_x, center_y = 500, 250
        
        # Случайный угол для позиции цели
        angle = random.uniform(0, 2 * math.pi)
        target_x = center_x + distance * math.cos(angle)
        target_y = center_y + distance * math.sin(angle)
        
        # Стартовая точка с пульсацией
        self.canvas.create_oval(center_x-8, center_y-8, center_x+8, center_y+8,
                               fill=self.colors['accent'], outline=self.colors['accent'], width=3)
        self.canvas.create_oval(center_x-3, center_y-3, center_x+3, center_y+3,
                               fill='white', outline='white')
        
        # Линия к цели (слабая)
        self.canvas.create_line(center_x, center_y, target_x, target_y,
                               fill='#333333', dash=(2, 4), width=1)
        
        # Целевая кнопка с градиентом (имитация)
        for i in range(3):
            offset = i * 2
            alpha_size = size + offset
            color_intensity = 255 - i * 30
            self.canvas.create_oval(
                target_x - alpha_size/2, target_y - alpha_size/2,
                target_x + alpha_size/2, target_y + alpha_size/2,
                fill=f'#{color_intensity:02x}4444', outline=''
            )
        
        # Основная цель
        self.target_button = self.canvas.create_oval(
            target_x - size/2, target_y - size/2,
            target_x + size/2, target_y + size/2,
            fill=self.colors['target'], outline='white', width=3
        )
        
        # Центральная точка цели
        self.canvas.create_oval(target_x-4, target_y-4, target_x+4, target_y+4,
                               fill='white', outline='white')
        
        self.current_distance = distance
        self.current_size = size
        self.start_time = time.time()
        
        self.canvas.tag_bind(self.target_button, "<Button-1>", self.on_target_click)
        
        self.status_label.config(text=f"Попытка {self.trial_count + 1}/{self.max_trials} | "
                                     f"Расстояние: {distance}px | Размер: {size}px")
    
    def on_target_click(self, event):
        if self.start_time is None:
            return
        
        reaction_time = (time.time() - self.start_time) * 1000
        
        # Расчет по закону Фитса
        a, b = 50, 150
        predicted_time = a + b * math.log2(self.current_distance / self.current_size + 1)
        
        self.results.append({
            "trial": self.trial_count + 1,
            "distance": self.current_distance,
            "size": self.current_size,
            "reaction_time": round(reaction_time, 2),
            "predicted_time": round(predicted_time, 2)
        })
        
        self.trial_count += 1
        self.start_time = None
        
        self.root.after(500, self.show_next_target)
    
    def finish_test(self):
        self.canvas.delete("all")
        self.start_button.config(state="normal")
        
        avg_time = sum(r["reaction_time"] for r in self.results) / len(self.results)
        avg_predicted = sum(r["predicted_time"] for r in self.results) / len(self.results)
        
        result_text = f"Тест завершен!\n\n"
        result_text += f"Среднее время реакции: {avg_time:.2f} мс\n"
        result_text += f"Предсказанное время: {avg_predicted:.2f} мс\n"
        result_text += f"Отклонение: {abs(avg_time - avg_predicted):.2f} мс"
        
        self.canvas.create_text(425, 275, text=result_text, 
                               font=("Arial", 14), justify="center")
        
        self.save_results(avg_time, avg_predicted)
        messagebox.showinfo("Результаты", result_text)
    
    def save_results(self, avg_time, avg_predicted):
        data = {
            "timestamp": datetime.now().isoformat(),
            "module": "Закон Фитса",
            "avg_reaction_time": avg_time,
            "avg_predicted_time": avg_predicted,
            "details": self.results
        }
        
        try:
            with open("results_fitts.json", "a", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False)
                f.write("\n")
        except Exception as e:
            print(f"Ошибка сохранения: {e}")
