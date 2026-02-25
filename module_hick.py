import tkinter as tk
from tkinter import messagebox
import time
import random
import json
import math
from datetime import datetime

class HickModule:
    def __init__(self, root):
        self.root = root
        self.root.title("Работа №3: Закон Хика")
        self.root.geometry("1100x750")
        self.root.resizable(False, False)
        
        self.results = []
        self.trial_count = 0
        self.max_trials = 20
        self.start_time = None
        
        self.choice_counts = [2, 4, 6, 8]
        
        # Цветовая схема
        self.colors = {
            'bg': '#1a1a2e',
            'card': '#0f3460',
            'accent': '#ffa500',
            'target': '#ffeb3b',
            'success': '#4caf50',
            'danger': '#f44336',
            'text': '#ffffff'
        }
        
        self.root.configure(bg=self.colors['bg'])
        self.setup_ui()
    
    def setup_ui(self):
        # Заголовок
        header = tk.Frame(self.root, bg=self.colors['bg'], height=120)
        header.pack(fill='x')
        
        tk.Label(header, text="🧩 ЗАКОН ХИКА",
                font=("Segoe UI", 32, "bold"),
                fg=self.colors['accent'], bg=self.colors['bg']).pack(pady=10)
        
        tk.Label(header, text="t = a + b × log₂(n + 1)",
                font=("Segoe UI", 14, "italic"),
                fg='#888888', bg=self.colors['bg']).pack()
        
        tk.Label(header, text="Найдите и кликните по кнопке с указанным номером",
                font=("Segoe UI", 11),
                fg='#aaaaaa', bg=self.colors['bg']).pack(pady=5)
        
        # Статус
        status_frame = tk.Frame(self.root, bg=self.colors['card'], height=50)
        status_frame.pack(fill='x', pady=5)
        
        self.status_label = tk.Label(status_frame, text="Попытка 0/20",
                                     font=("Segoe UI", 12, "bold"),
                                     fg=self.colors['text'], bg=self.colors['card'])
        self.status_label.pack(pady=12)
        
        # Целевой номер - большой и заметный
        self.target_frame = tk.Frame(self.root, bg=self.colors['target'],
                                     height=100,
                                     highlightbackground=self.colors['accent'],
                                     highlightthickness=4)
        self.target_frame.pack(fill='x', pady=10)
        self.target_frame.pack_propagate(False)
        
        tk.Label(self.target_frame, text="НАЙДИТЕ НОМЕР:",
                font=("Segoe UI", 12, "bold"),
                fg='#333333', bg=self.colors['target']).pack(pady=5)
        
        self.target_label = tk.Label(self.target_frame, text="",
                                     font=("Segoe UI", 42, "bold"),
                                     fg='#000000', bg=self.colors['target'])
        self.target_label.pack()
        
        # Рабочая область для кнопок
        self.button_frame = tk.Frame(self.root, bg=self.colors['bg'],
                                     width=1000, height=400)
        self.button_frame.pack(pady=15)
        
        # Кнопка старта
        self.start_button = tk.Button(self.root, text="▶ НАЧАТЬ ТЕСТ",
                                      command=self.start_test,
                                      font=("Segoe UI", 14, "bold"),
                                      bg=self.colors['accent'], fg='white',
                                      relief='flat', cursor='hand2',
                                      width=20, height=2,
                                      activebackground='#ffb733')
        self.start_button.pack(pady=10)
    
    def start_test(self):
        self.start_button.config(state="disabled")
        self.results = []
        self.trial_count = 0
        self.show_next_choice()
    
    def show_next_choice(self):
        if self.trial_count >= self.max_trials:
            self.finish_test()
            return
        
        # Очистка
        for widget in self.button_frame.winfo_children():
            widget.destroy()
        
        # Случайное количество вариантов
        n_choices = random.choice(self.choice_counts)
        self.target_number = random.randint(1, n_choices)
        
        self.target_label.config(text=str(self.target_number))
        
        # Создание кнопок с улучшенным дизайном
        numbers = list(range(1, n_choices + 1))
        random.shuffle(numbers)
        
        cols = min(4, n_choices)
        rows = (n_choices + cols - 1) // cols
        
        button_colors = ['#e74c3c', '#3498db', '#2ecc71', '#f39c12',
                        '#9b59b6', '#1abc9c', '#e67e22', '#34495e']
        
        for i, num in enumerate(numbers):
            row = i // cols
            col = i % cols
            
            btn_color = button_colors[i % len(button_colors)]
            
            btn = tk.Button(self.button_frame, text=str(num),
                           font=("Segoe UI", 24, "bold"),
                           width=6, height=3,
                           bg=btn_color, fg='white',
                           relief='flat', cursor='hand2',
                           activebackground=btn_color,
                           activeforeground='white',
                           command=lambda n=num: self.on_choice_click(n))
            btn.grid(row=row, column=col, padx=15, pady=15)
            
            # Эффект наведения
            btn.bind('<Enter>', lambda e, c=btn_color: e.widget.config(
                highlightbackground='white', highlightthickness=4))
            btn.bind('<Leave>', lambda e: e.widget.config(highlightthickness=0))
        
        self.current_n_choices = n_choices
        self.start_time = time.time()
        
        self.status_label.config(text=f"Попытка {self.trial_count + 1}/{self.max_trials} | "
                                     f"Вариантов: {n_choices}")
    
    def on_choice_click(self, chosen_number):
        if self.start_time is None:
            return
        
        reaction_time = (time.time() - self.start_time) * 1000
        correct = (chosen_number == self.target_number)
        
        # Расчет по закону Хика
        a, b = 50, 150
        predicted_time = a + b * math.log2(self.current_n_choices + 1)
        
        self.results.append({
            "trial": self.trial_count + 1,
            "n_choices": self.current_n_choices,
            "target": self.target_number,
            "chosen": chosen_number,
            "correct": correct,
            "reaction_time": round(reaction_time, 2),
            "predicted_time": round(predicted_time, 2)
        })
        
        self.trial_count += 1
        self.start_time = None
        
        self.root.after(500, self.show_next_choice)
    
    def finish_test(self):
        for widget in self.button_frame.winfo_children():
            widget.destroy()
        
        self.start_button.config(state="normal")
        self.target_label.config(text="Тест завершен!")
        
        avg_time = sum(r["reaction_time"] for r in self.results) / len(self.results)
        avg_predicted = sum(r["predicted_time"] for r in self.results) / len(self.results)
        correct_count = sum(1 for r in self.results if r["correct"])
        
        result_text = f"Тест завершен!\n\n"
        result_text += f"Среднее время реакции: {avg_time:.2f} мс\n"
        result_text += f"Предсказанное время: {avg_predicted:.2f} мс\n"
        result_text += f"Правильных ответов: {correct_count}/{self.max_trials}\n"
        result_text += f"Точность: {(correct_count/self.max_trials)*100:.1f}%"
        
        result_label = tk.Label(self.button_frame, text=result_text, 
                               font=("Arial", 14), justify="center")
        result_label.pack(expand=True)
        
        self.save_results(avg_time, avg_predicted, correct_count)
        messagebox.showinfo("Результаты", result_text)
    
    def save_results(self, avg_time, avg_predicted, correct_count):
        data = {
            "timestamp": datetime.now().isoformat(),
            "module": "Закон Хика",
            "avg_reaction_time": avg_time,
            "avg_predicted_time": avg_predicted,
            "correct_count": correct_count,
            "total_trials": self.max_trials,
            "details": self.results
        }
        
        try:
            with open("results_hick.json", "a", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False)
                f.write("\n")
        except Exception as e:
            print(f"Ошибка сохранения: {e}")
