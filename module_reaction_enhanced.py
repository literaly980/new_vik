import tkinter as tk
from tkinter import messagebox
import time
import random
import json
import math
from datetime import datetime

class ReactionModuleEnhanced:
    def __init__(self, root):
        self.root = root
        self.root.title("⚡ Работа №1: Простая и сложная реакция")
        self.root.geometry("1400x900")
        self.root.resizable(False, False)
        
        self.mode = None
        self.results = []
        self.start_time = None
        self.trial_count = 0
        self.max_trials = 10
        
        # Премиум цветовая схема
        self.colors = {
            'bg': '#0a0e27',
            'card': '#151a30',
            'accent': '#00d9ff',
            'success': '#00ff88',
            'danger': '#ff4757',
            'warning': '#ffa502',
            'text': '#ffffff',
            'glow': '#00ffff'
        }
        
        self.root.configure(bg=self.colors['bg'])
        
        # Анимационные переменные
        self.pulse_radius = 0
        self.pulse_growing = True
        self.particles = []
        
        self.setup_ui()
        self.create_particles()
        self.animate_particles()
    
    def create_particles(self):
        """Создание частиц для фона"""
        for _ in range(30):
            self.particles.append({
                'x': random.randint(0, 1400),
                'y': random.randint(0, 900),
                'vx': random.uniform(-0.3, 0.3),
                'vy': random.uniform(-0.3, 0.3),
                'size': random.randint(1, 2)
            })
    
    def animate_particles(self):
        """Анимация частиц"""
        self.work_canvas.delete('particle')
        
        for p in self.particles:
            p['x'] += p['vx']
            p['y'] += p['vy']
            
            if p['x'] < 0 or p['x'] > 1300:
                p['vx'] *= -1
            if p['y'] < 0 or p['y'] > 500:
                p['vy'] *= -1
            
            self.work_canvas.create_oval(
                p['x'], p['y'], p['x'] + p['size'], p['y'] + p['size'],
                fill='#ffffff', outline='', stipple='gray50',
                tags='particle'
            )
        
        self.root.after(50, self.animate_particles)
    
    def setup_ui(self):
        # Анимированный заголовок
        header_canvas = tk.Canvas(
            self.root, width=1400, height=120,
            bg=self.colors['bg'], highlightthickness=0
        )
        header_canvas.pack()
        
        # Эффект свечения для заголовка
        for offset in range(8, 0, -2):
            alpha = 255 - (offset * 25)
            glow_color = f'#00{alpha:02x}ff'
            header_canvas.create_text(
                700, 40, text="⚡ ТЕСТ РЕАКЦИИ",
                font=("Segoe UI", 36, "bold"),
                fill=glow_color
            )
        
        header_canvas.create_text(
            700, 40, text="⚡ ТЕСТ РЕАКЦИИ",
            font=("Segoe UI", 36, "bold"),
            fill=self.colors['accent']
        )
        
        header_canvas.create_text(
            700, 85, text="Измерение времени простой и сложной реакции",
            font=("Segoe UI", 12),
            fill='#8892b0'
        )
        
        # Выбор режима - премиум карточки
        mode_frame = tk.Frame(self.root, bg=self.colors['bg'])
        mode_frame.pack(pady=20)
        
        self.create_mode_card(mode_frame, "simple", 0)
        self.create_mode_card(mode_frame, "complex", 1)
        
        # Прогресс с анимацией
        progress_frame = tk.Frame(self.root, bg=self.colors['bg'])
        progress_frame.pack(pady=15)
        
        self.progress_label = tk.Label(
            progress_frame, text="Попытка 0/10",
            font=("Segoe UI", 14, "bold"),
            fg=self.colors['text'], bg=self.colors['bg']
        )
        self.progress_label.pack(pady=5)
        
        # Прогресс-бар с градиентом
        self.progress_canvas = tk.Canvas(
            progress_frame, width=800, height=30,
            bg=self.colors['bg'], highlightthickness=0
        )
        self.progress_canvas.pack()
        
        # Рабочая область с эффектами
        work_frame = tk.Frame(self.root, bg=self.colors['bg'])
        work_frame.pack(pady=20)
        
        self.work_canvas = tk.Canvas(
            work_frame, width=1300, height=500,
            bg=self.colors['card'],
            highlightbackground=self.colors['accent'],
            highlightthickness=3
        )
        self.work_canvas.pack()
        
        # Начальное сообщение
        self.info_text_id = self.work_canvas.create_text(
            650, 250, text="Выберите режим для начала",
            font=("Segoe UI", 18, "bold"),
            fill='#666666'
        )
    
    def create_mode_card(self, parent, mode, index):
        """Создание карточки выбора режима"""
        if mode == "simple":
            title = "🟢 ПРОСТАЯ РЕАКЦИЯ"
            desc = "Нажмите ПРОБЕЛ при появлении сигнала"
            color = self.colors['success']
            x_pos = 50
        else:
            title = "🔴 СЛОЖНАЯ РЕАКЦИЯ"
            desc = "Нажмите клавишу соответствующую цвету"
            color = self.colors['danger']
            x_pos = 700
        
        # Canvas для карточки
        card_canvas = tk.Canvas(
            parent, width=600, height=140,
            bg=self.colors['bg'], highlightthickness=0
        )
        card_canvas.pack(side='left', padx=25)
        
        # Тень
        card_canvas.create_rectangle(
            5, 5, 605, 145,
            fill='#000000', outline='', stipple='gray50'
        )
        
        # Фон карточки с градиентом
        for i in range(140):
            factor = i / 140
            bg_color = self.interpolate_color(self.colors['card'], '#1a1f3a', factor)
            card_canvas.create_line(0, i, 600, i, fill=bg_color)
        
        # Обводка
        card_canvas.create_rectangle(
            0, 0, 600, 140,
            outline=color, width=3
        )
        
        # Заголовок
        card_canvas.create_text(
            300, 35, text=title,
            font=("Segoe UI", 16, "bold"),
            fill=color
        )
        
        # Описание
        card_canvas.create_text(
            300, 70, text=desc,
            font=("Segoe UI", 10),
            fill='#cccccc'
        )
        
        # Кнопка
        btn_y = 105
        self.create_card_button(card_canvas, 300, btn_y, mode, color)
    
    def create_card_button(self, canvas, x, y, mode, color):
        """Создание кнопки на карточке"""
        btn_w, btn_h = 180, 40
        
        # Тень кнопки
        canvas.create_rectangle(
            x - btn_w/2 + 2, y - btn_h/2 + 2,
            x + btn_w/2 + 2, y + btn_h/2 + 2,
            fill='#000000', outline='', stipple='gray50'
        )
        
        # Фон кнопки
        btn_rect = canvas.create_rectangle(
            x - btn_w/2, y - btn_h/2,
            x + btn_w/2, y + btn_h/2,
            fill=color, outline='white', width=2,
            tags=f'btn_{mode}'
        )
        
        # Текст
        btn_text = canvas.create_text(
            x, y, text="▶ НАЧАТЬ",
            font=("Segoe UI", 11, "bold"),
            fill='white', tags=f'btn_{mode}'
        )
        
        # События
        canvas.tag_bind(f'btn_{mode}', '<Button-1>',
                       lambda e, m=mode: self.start_test(m))
        canvas.tag_bind(f'btn_{mode}', '<Enter>',
                       lambda e: canvas.config(cursor='hand2'))
        canvas.tag_bind(f'btn_{mode}', '<Leave>',
                       lambda e: canvas.config(cursor=''))
    
    def update_progress(self):
        """Обновление прогресс-бара с анимацией"""
        self.progress_label.config(text=f"Попытка {self.trial_count}/{self.max_trials}")
        
        self.progress_canvas.delete('all')
        
        # Фон
        self.progress_canvas.create_rectangle(
            0, 0, 800, 30,
            fill=self.colors['card'], outline=self.colors['accent'], width=2
        )
        
        # Заполнение с градиентом
        if self.trial_count > 0:
            fill_width = (self.trial_count / self.max_trials) * 800
            
            for i in range(int(fill_width)):
                factor = i / 800
                color = self.interpolate_color(self.colors['accent'], '#00ffaa', factor)
                self.progress_canvas.create_line(i, 0, i, 30, fill=color)
            
            # Блик
            self.progress_canvas.create_rectangle(
                0, 0, fill_width, 10,
                fill='#ffffff', outline='', stipple='gray25'
            )
        
        # Текст процента
        percent = int((self.trial_count / self.max_trials) * 100)
        self.progress_canvas.create_text(
            400, 15, text=f'{percent}%',
            font=("Segoe UI", 12, "bold"),
            fill='white'
        )
    
    def start_test(self, mode):
        self.mode = mode
        self.results = []
        self.trial_count = 0
        
        self.work_canvas.delete('all')
        
        if mode == "simple":
            msg = "Приготовьтесь...\n\nНажмите ПРОБЕЛ когда увидите сигнал"
        else:
            msg = "Приготовьтесь...\n\nR=Красный | G=Зеленый | B=Синий | Y=Желтый"
        
        self.info_text_id = self.work_canvas.create_text(
            650, 250, text=msg,
            font=("Segoe UI", 16), fill=self.colors['text']
        )
        
        self.update_progress()
        self.root.bind("<space>", self.on_key_press)
        self.root.bind("<KeyPress>", self.on_key_press)
        
        self.root.after(random.randint(1500, 3000), self.show_signal)
    
    def show_signal(self):
        if self.trial_count >= self.max_trials:
            self.finish_test()
            return
        
        self.work_canvas.delete('all')
        self.start_time = time.time()
        
        if self.mode == "simple":
            # Красный экран с пульсацией
            self.work_canvas.config(bg=self.colors['danger'])
            
            # Эффект свечения
            for r in range(200, 50, -30):
                self.work_canvas.create_oval(
                    650 - r, 250 - r, 650 + r, 250 + r,
                    outline='#ffffff', width=2, stipple='gray25'
                )
            
            self.info_text_id = self.work_canvas.create_text(
                650, 250, text="⚡ НАЖМИТЕ ПРОБЕЛ! ⚡",
                font=("Segoe UI", 38, "bold"),
                fill='white'
            )
            
            self.animate_pulse()
        else:
            colors = [
                ("#ff4757", "R", "КРАСНЫЙ"),
                ("#2ed573", "G", "ЗЕЛЕНЫЙ"),
                ("#1e90ff", "B", "СИНИЙ"),
                ("#ffa502", "Y", "ЖЕЛТЫЙ")
            ]
            self.current_color = random.choice(colors)
            
            self.work_canvas.config(bg=self.current_color[0])
            
            # Эффект взрыва
            for r in range(300, 100, -40):
                alpha = int((r / 300) * 100)
                self.work_canvas.create_oval(
                    650 - r, 250 - r, 650 + r, 250 + r,
                    outline='#ffffff', width=3, stipple='gray25'
                )
            
            self.info_text_id = self.work_canvas.create_text(
                650, 200, text=f"⚡ НАЖМИТЕ {self.current_color[1]}! ⚡",
                font=("Segoe UI", 32, "bold"),
                fill='white'
            )
            
            self.work_canvas.create_text(
                650, 300, text=self.current_color[2],
                font=("Segoe UI", 24, "bold"),
                fill='white'
            )
    
    def animate_pulse(self):
        """Анимация пульсации"""
        if self.start_time is None:
            return
        
        if self.pulse_growing:
            self.pulse_radius += 5
            if self.pulse_radius >= 100:
                self.pulse_growing = False
        else:
            self.pulse_radius -= 5
            if self.pulse_radius <= 0:
                self.pulse_growing = True
        
        self.work_canvas.delete('pulse')
        
        for i in range(3):
            r = self.pulse_radius - (i * 20)
            if r > 0:
                self.work_canvas.create_oval(
                    650 - r, 250 - r, 650 + r, 250 + r,
                    outline='white', width=3 - i,
                    tags='pulse'
                )
        
        self.root.after(50, self.animate_pulse)
    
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
        self.pulse_radius = 0
        
        # Показать результат с эффектом
        self.show_result_animation(reaction_time, correct)
    
    def show_result_animation(self, reaction_time, correct):
        """Анимация результата"""
        self.work_canvas.delete('all')
        self.work_canvas.config(bg=self.colors['card'])
        
        result_color = self.colors['success'] if correct else self.colors['danger']
        result_text = "✓ ВЕРНО" if correct else "✗ ОШИБКА"
        
        # Эффект взрыва
        for r in range(250, 50, -30):
            alpha = int((r / 250) * 150)
            self.work_canvas.create_oval(
                650 - r, 250 - r, 650 + r, 250 + r,
                outline=result_color, width=2, stipple='gray25'
            )
        
        # Текст результата
        self.work_canvas.create_text(
            650, 200, text=result_text,
            font=("Segoe UI", 32, "bold"),
            fill=result_color
        )
        
        self.work_canvas.create_text(
            650, 280, text=f"⏱ {reaction_time:.0f} мс",
            font=("Segoe UI", 28, "bold"),
            fill=self.colors['text']
        )
        
        self.update_progress()
        self.root.after(1200, self.show_signal)
    
    def finish_test(self):
        self.root.unbind("<space>")
        self.root.unbind("<KeyPress>")
        
        avg_time = sum(r["reaction_time"] for r in self.results) / len(self.results)
        correct_count = sum(1 for r in self.results if r["correct"])
        accuracy = (correct_count/self.max_trials)*100
        
        self.work_canvas.delete('all')
        self.work_canvas.config(bg=self.colors['card'])
        
        # Финальная анимация
        for r in range(300, 100, -40):
            self.work_canvas.create_oval(
                650 - r, 250 - r, 650 + r, 250 + r,
                outline=self.colors['success'], width=2, stipple='gray25'
            )
        
        result_text = f"🎉 ТЕСТ ЗАВЕРШЕН!\n\n⏱ Среднее время: {avg_time:.0f} мс\n\n✓ Точность: {correct_count}/{self.max_trials} ({accuracy:.0f}%)"
        
        result_color = self.colors['success'] if accuracy >= 80 else self.colors['warning']
        
        self.work_canvas.create_text(
            650, 250, text=result_text,
            font=("Segoe UI", 22, "bold"),
            fill=result_color, justify='center'
        )
        
        self.update_progress()
        self.save_results(avg_time, correct_count)
        
        self.root.after(2000, lambda: messagebox.showinfo("Результаты",
            f"Тест завершен!\n\nСреднее время реакции: {avg_time:.2f} мс\n"
            f"Правильных ответов: {correct_count}/{self.max_trials}\n"
            f"Точность: {accuracy:.1f}%"))
    
    def interpolate_color(self, color1, color2, factor):
        """Интерполяция цветов"""
        c1 = tuple(int(color1.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))
        c2 = tuple(int(color2.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))
        
        r = int(c1[0] + (c2[0] - c1[0]) * factor)
        g = int(c1[1] + (c2[1] - c1[1]) * factor)
        b = int(c1[2] + (c2[2] - c1[2]) * factor)
        
        return f'#{r:02x}{g:02x}{b:02x}'
    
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


if __name__ == "__main__":
    root = tk.Tk()
    app = ReactionModuleEnhanced(root)
    root.mainloop()
