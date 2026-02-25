import tkinter as tk
from tkinter import messagebox
import time
import random
import json
from datetime import datetime

class ReactionModule:
    def __init__(self, root):
        self.root = root
        self.root.title("Работа №1: Простая и сложная реакция")
        self.root.geometry("1000x700")
        self.root.resizable(False, False)
        
        self.mode = None
        self.results = []
        self.start_time = None
        self.trial_count = 0
        self.max_trials = 10
        
        # Цветовая схема
        self.colors = {
            'bg': '#0f0f23',
            'card': '#1a1a2e',
            'accent': '#00d9ff',
            'success': '#00ff88',
            'danger': '#ff4757',
            'warning': '#ffa502',
            'text': '#ffffff'
        }
        
        self.root.configure(bg=self.colors['bg'])
        self.setup_ui()
    
    def setup_ui(self):
        # Заголовок
        header = tk.Frame(self.root, bg=self.colors['bg'], height=100)
        header.pack(fill='x', pady=20)
        
        tk.Label(header, text="⚡ ТЕСТ РЕАКЦИИ", 
                font=("Segoe UI", 28, "bold"),
                fg=self.colors['accent'], bg=self.colors['bg']).pack()
        
        tk.Label(header, text="Измерение времени простой и сложной реакции",
                font=("Segoe UI", 11),
                fg='#aaaaaa', bg=self.colors['bg']).pack(pady=5)
        
        # Выбор режима - карточки
        mode_frame = tk.Frame(self.root, bg=self.colors['bg'])
        mode_frame.pack(pady=20)
        
        # Простая реакция
        simple_card = tk.Frame(mode_frame, bg=self.colors['card'], 
                              highlightbackground=self.colors['success'],
                              highlightthickness=3, width=400, height=120)
        simple_card.pack(side='left', padx=20)
        simple_card.pack_propagate(False)
        
        tk.Label(simple_card, text="🟢 ПРОСТАЯ РЕАКЦИЯ",
                font=("Segoe UI", 14, "bold"),
                fg=self.colors['success'], bg=self.colors['card']).pack(pady=10)
        
        tk.Label(simple_card, text="Нажмите ПРОБЕЛ при появлении сигнала",
                font=("Segoe UI", 9),
                fg='#cccccc', bg=self.colors['card']).pack()
        
        btn_simple = tk.Button(simple_card, text="▶ НАЧАТЬ",
                              command=lambda: self.start_test("simple"),
                              bg=self.colors['success'], fg='black',
                              font=("Segoe UI", 10, "bold"),
                              relief='flat', cursor='hand2',
                              activebackground='#00ff99')
        btn_simple.pack(pady=10)
        
        # Сложная реакция
        complex_card = tk.Frame(mode_frame, bg=self.colors['card'],
                               highlightbackground=self.colors['danger'],
                               highlightthickness=3, width=400, height=120)
        complex_card.pack(side='left', padx=20)
        complex_card.pack_propagate(False)
        
        tk.Label(complex_card, text="🔴 СЛОЖНАЯ РЕАКЦИЯ",
                font=("Segoe UI", 14, "bold"),
                fg=self.colors['danger'], bg=self.colors['card']).pack(pady=10)
        
        tk.Label(complex_card, text="Нажмите клавишу соответствующую цвету",
                font=("Segoe UI", 9),
                fg='#cccccc', bg=self.colors['card']).pack()
        
        btn_complex = tk.Button(complex_card, text="▶ НАЧАТЬ",
                               command=lambda: self.start_test("complex"),
                               bg=self.colors['danger'], fg='white',
                               font=("Segoe UI", 10, "bold"),
                               relief='flat', cursor='hand2',
                               activebackground='#ff5566')
        btn_complex.pack(pady=10)
        
        # Прогресс бар
        self.progress_frame = tk.Frame(self.root, bg=self.colors['bg'])
        self.progress_frame.pack(pady=10)
        
        self.progress_label = tk.Label(self.progress_frame, text="Попытка 0/10",
                                       font=("Segoe UI", 11, "bold"),
                                       fg=self.colors['text'], bg=self.colors['bg'])
        self.progress_label.pack()
        
        self.progress_canvas = tk.Canvas(self.progress_frame, width=600, height=20,
                                         bg=self.colors['card'], highlightthickness=0)
        self.progress_canvas.pack(pady=5)
        
        # Рабочая область
        self.work_frame = tk.Frame(self.root, bg=self.colors['card'], 
                                   width=900, height=350,
                                   highlightbackground=self.colors['accent'],
                                   highlightthickness=2)
        self.work_frame.pack(pady=20)
        self.work_frame.pack_propagate(False)
        
        self.info_label = tk.Label(self.work_frame, text="Выберите режим для начала",
                                  font=("Segoe UI", 16, "bold"),
                                  fg='#888888', bg=self.colors['card'])
        self.info_label.place(relx=0.5, rely=0.5, anchor="center")
    
    def start_test(self, mode):
        self.mode = mode
        self.results = []
        self.trial_count = 0
        
        if mode == "simple":
            self.info_label.config(text="Приготовьтесь...\n\nНажмите ПРОБЕЛ когда увидите сигнал",
                                  fg=self.colors['text'], bg=self.colors['card'],
                                  font=("Segoe UI", 14))
        else:
            self.info_label.config(text="Приготовьтесь...\n\nR=Красный | G=Зеленый | B=Синий | Y=Желтый",
                                  fg=self.colors['text'], bg=self.colors['card'],
                                  font=("Segoe UI", 14))
        
        self.update_progress()
        self.root.bind("<space>", self.on_key_press)
        self.root.bind("<KeyPress>", self.on_key_press)
        
        self.root.after(random.randint(1500, 3000), self.show_signal)
    
    def update_progress(self):
        """Обновление прогресс-бара"""
        self.progress_label.config(text=f"Попытка {self.trial_count}/{self.max_trials}")
        
        self.progress_canvas.delete("all")
        progress_width = (self.trial_count / self.max_trials) * 600
        
        # Фон прогресс-бара
        self.progress_canvas.create_rectangle(0, 0, 600, 20, 
                                             fill=self.colors['card'], outline='')
        
        # Заполненная часть
        if progress_width > 0:
            self.progress_canvas.create_rectangle(0, 0, progress_width, 20,
                                                 fill=self.colors['accent'], outline='')
    
    def show_signal(self):
        if self.trial_count >= self.max_trials:
            self.finish_test()
            return
        
        self.start_time = time.time()
        
        if self.mode == "simple":
            self.work_frame.config(bg=self.colors['danger'])
            self.info_label.config(text="⚡ НАЖМИТЕ ПРОБЕЛ! ⚡",
                                  font=("Segoe UI", 32, "bold"),
                                  fg='white', bg=self.colors['danger'])
        else:
            colors = [
                ("#ff4757", "R", "КРАСНЫЙ"),
                ("#2ed573", "G", "ЗЕЛЕНЫЙ"),
                ("#1e90ff", "B", "СИНИЙ"),
                ("#ffa502", "Y", "ЖЕЛТЫЙ")
            ]
            self.current_color = random.choice(colors)
            self.work_frame.config(bg=self.current_color[0])
            self.info_label.config(text=f"⚡ НАЖМИТЕ {self.current_color[1]} ⚡\n\n{self.current_color[2]}",
                                  font=("Segoe UI", 28, "bold"),
                                  fg='white', bg=self.current_color[0])
    
    def on_key_press(self, event):
        if self.start_time is None:
            return
        
        reaction_time = (time.time() - self.start_time) * 1000
        
        correct = True
        if self.mode == "complex":
            key_map = {"r": "#ff4757", "g": "#2ed573", "b": "#1e90ff", "y": "#ffa502"}
            if event.char.lower() not in key_map or key_map[event.char.lower()] != self.current_color[0]:
                correct = False
        elif self.mode == "simple" and event.keysym != "space":
            return
        
        self.results.append({
            "trial": self.trial_count + 1,
            "reaction_time": round(reaction_time, 2),
            "correct": correct
        })
        
        self.trial_count += 1
        self.start_time = None
        
        # Анимация результата
        result_color = self.colors['success'] if correct else self.colors['danger']
        result_text = "✓ ВЕРНО" if correct else "✗ ОШИБКА"
        
        self.work_frame.config(bg=self.colors['card'])
        self.info_label.config(
            text=f"{result_text}\n\n⏱ {reaction_time:.0f} мс",
            font=("Segoe UI", 24, "bold"),
            fg=result_color, bg=self.colors['card']
        )
        
        self.update_progress()
        self.root.after(1200, self.show_signal)
    
    def finish_test(self):
        self.root.unbind("<space>")
        self.root.unbind("<KeyPress>")
        
        avg_time = sum(r["reaction_time"] for r in self.results) / len(self.results)
        correct_count = sum(1 for r in self.results if r["correct"])
        accuracy = (correct_count/self.max_trials)*100
        
        # Красивое отображение результатов
        self.work_frame.config(bg=self.colors['card'])
        
        result_text = f"🎉 ТЕСТ ЗАВЕРШЕН!\n\n"
        result_text += f"⏱ Среднее время: {avg_time:.0f} мс\n\n"
        result_text += f"✓ Точность: {correct_count}/{self.max_trials} ({accuracy:.0f}%)"
        
        result_color = self.colors['success'] if accuracy >= 80 else self.colors['warning']
        
        self.info_label.config(text=result_text,
                              font=("Segoe UI", 18, "bold"),
                              fg=result_color, bg=self.colors['card'])
        
        self.update_progress()
        self.save_results(avg_time, correct_count)
        
        # Показать детальные результаты
        self.root.after(2000, lambda: messagebox.showinfo("Результаты", 
            f"Тест завершен!\n\n"
            f"Среднее время реакции: {avg_time:.2f} мс\n"
            f"Правильных ответов: {correct_count}/{self.max_trials}\n"
            f"Точность: {accuracy:.1f}%"))
    
    def save_results(self, avg_time, correct_count):
        data = {
            "timestamp": datetime.now().isoformat(),
            "mode": "Простая реакция" if self.mode == "simple" else "Сложная реакция",
            "avg_reaction_time": avg_time,
            "correct_count": correct_count,
            "total_trials": self.max_trials,
            "details": self.results
        }
        
        try:
            with open("results_reaction.json", "a", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False)
                f.write("\n")
        except Exception as e:
            print(f"Ошибка сохранения: {e}")
