import tkinter as tk
from tkinter import messagebox
import math
import random

class EnhancedMainWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("ПП Тренажер - Premium Edition")
        self.root.geometry("1200x800")
        self.root.resizable(False, False)
        
        # Премиум цветовая схема
        self.colors = {
            'bg_dark': '#0a0e27',
            'bg_medium': '#151a30',
            'bg_light': '#1f2544',
            'accent1': '#00d9ff',
            'accent2': '#7b68ee',
            'accent3': '#ff6b6b',
            'accent4': '#ffa500',
            'text': '#ffffff',
            'text_dim': '#8892b0',
            'glow': '#00ffff'
        }
        
        self.root.configure(bg=self.colors['bg_dark'])
        
        # Анимационные переменные
        self.animation_frame = 0
        self.particles = []
        
        self.create_animated_background()
        self.create_header()
        self.create_module_cards()
        self.create_footer()
        
        # Запуск анимаций
        self.animate_background()
    
    def create_animated_background(self):
        """Создание анимированного фона"""
        self.bg_canvas = tk.Canvas(
            self.root, width=1200, height=800,
            bg=self.colors['bg_dark'], highlightthickness=0
        )
        self.bg_canvas.place(x=0, y=0)
        
        # Создание частиц
        for _ in range(50):
            self.particles.append({
                'x': random.randint(0, 1200),
                'y': random.randint(0, 800),
                'vx': random.uniform(-0.5, 0.5),
                'vy': random.uniform(-0.5, 0.5),
                'size': random.randint(1, 3),
                'opacity': random.randint(30, 100)
            })
        
        # Декоративные круги
        self.bg_canvas.create_oval(
            -100, -100, 300, 300,
            fill='', outline=self.colors['accent2'],
            width=2, stipple='gray25'
        )
        self.bg_canvas.create_oval(
            900, 500, 1300, 900,
            fill='', outline=self.colors['accent1'],
            width=2, stipple='gray25'
        )
    
    def animate_background(self):
        """Анимация фона"""
        self.bg_canvas.delete('particle')
        
        for particle in self.particles:
            # Обновление позиции
            particle['x'] += particle['vx']
            particle['y'] += particle['vy']
            
            # Отскок от границ
            if particle['x'] < 0 or particle['x'] > 1200:
                particle['vx'] *= -1
            if particle['y'] < 0 or particle['y'] > 800:
                particle['vy'] *= -1
            
            # Рисование частицы
            opacity_hex = f'{particle["opacity"]:02x}'
            color = f'#{opacity_hex}{opacity_hex}ff'
            
            self.bg_canvas.create_oval(
                particle['x'], particle['y'],
                particle['x'] + particle['size'],
                particle['y'] + particle['size'],
                fill=color, outline='',
                tags='particle'
            )
        
        self.animation_frame += 1
        self.root.after(50, self.animate_background)
    
    def create_header(self):
        """Создание заголовка с эффектами"""
        header_frame = tk.Frame(self.root, bg=self.colors['bg_dark'])
        header_frame.place(x=0, y=50, width=1200, height=150)
        
        # Главный заголовок с градиентом (имитация через Canvas)
        title_canvas = tk.Canvas(
            header_frame, width=800, height=80,
            bg=self.colors['bg_dark'], highlightthickness=0
        )
        title_canvas.pack()
        
        # Эффект свечения для заголовка
        for offset in range(10, 0, -2):
            alpha = 255 - (offset * 20)
            glow_color = f'#00{alpha:02x}ff'
            title_canvas.create_text(
                400, 40, text="🧠 ПП ТРЕНАЖЕР",
                font=("Segoe UI", 42, "bold"),
                fill=glow_color
            )
        
        # Основной текст заголовка
        title_canvas.create_text(
            400, 40, text="🧠 ПП ТРЕНАЖЕР",
            font=("Segoe UI", 42, "bold"),
            fill=self.colors['accent1']
        )
        
        # Подзаголовок
        subtitle = tk.Label(
            header_frame,
            text="ПРОФЕССИОНАЛЬНАЯ СИСТЕМА ИССЛЕДОВАНИЯ РЕАКЦИИ ПОЛЬЗОВАТЕЛЯ",
            font=("Segoe UI", 11, "bold"),
            fg=self.colors['text_dim'],
            bg=self.colors['bg_dark']
        )
        subtitle.pack(pady=10)
        
        # Анимированная линия
        line_canvas = tk.Canvas(
            header_frame, width=600, height=4,
            bg=self.colors['bg_dark'], highlightthickness=0
        )
        line_canvas.pack()
        
        # Градиентная линия
        for i in range(600):
            factor = abs(math.sin(i / 100))
            color_val = int(factor * 255)
            color = f'#00{color_val:02x}ff'
            line_canvas.create_line(i, 0, i, 4, fill=color)
    
    def create_module_cards(self):
        """Создание карточек модулей с 3D эффектом"""
        cards_frame = tk.Frame(self.root, bg=self.colors['bg_dark'])
        cards_frame.place(x=100, y=250, width=1000, height=400)
        
        modules = [
            {
                'icon': '⚡',
                'title': 'РАБОТА №1',
                'subtitle': 'Простая и сложная реакция',
                'desc': 'Измерение латентного периода\nи времени реакции выбора',
                'formula': 'T₀ = a + b × I',
                'color': self.colors['accent1'],
                'gradient': ['#00d9ff', '#0099cc'],
                'command': self.open_reaction_module,
                'x': 0
            },
            {
                'icon': '🎯',
                'title': 'РАБОТА №2',
                'subtitle': 'Закон Фитса',
                'desc': 'Зависимость времени от\nрасстояния и размера объекта',
                'formula': 't = a + b × log₂(S/D+1)',
                'color': self.colors['accent2'],
                'gradient': ['#7b68ee', '#5a4bcc'],
                'command': self.open_fitts_module,
                'x': 330
            },
            {
                'icon': '🧩',
                'title': 'РАБОТА №3',
                'subtitle': 'Закон Хика',
                'desc': 'Влияние количества вариантов\nна скорость выбора',
                'formula': 't = a + b × log₂(n+1)',
                'color': self.colors['accent4'],
                'gradient': ['#ffa500', '#cc8400'],
                'command': self.open_hick_module,
                'x': 660
            }
        ]
        
        for module in modules:
            self.create_3d_card(cards_frame, module)
    
    def create_3d_card(self, parent, module):
        """Создание 3D карточки модуля"""
        # Canvas для карточки
        card_canvas = tk.Canvas(
            parent, width=300, height=380,
            bg=self.colors['bg_dark'], highlightthickness=0
        )
        card_canvas.place(x=module['x'], y=0)
        
        # Тень (3D эффект)
        card_canvas.create_rectangle(
            8, 8, 308, 388,
            fill='#000000', outline='', stipple='gray50'
        )
        
        # Фон карточки с градиентом
        steps = 30
        for i in range(steps):
            y1 = i * (380 / steps)
            y2 = (i + 1) * (380 / steps)
            
            factor = i / steps
            color = self.interpolate_color(
                self.colors['bg_medium'],
                self.colors['bg_light'],
                factor
            )
            
            card_canvas.create_rectangle(
                0, y1, 300, y2,
                fill=color, outline=''
            )
        
        # Обводка с эффектом свечения
        card_canvas.create_rectangle(
            0, 0, 300, 380,
            outline=module['color'], width=3
        )
        card_canvas.create_rectangle(
            -2, -2, 302, 382,
            outline=module['color'], width=1, stipple='gray50'
        )
        
        # Иконка
        card_canvas.create_text(
            150, 50, text=module['icon'],
            font=("Segoe UI", 48),
            fill=module['color']
        )
        
        # Заголовок
        card_canvas.create_text(
            150, 120, text=module['title'],
            font=("Segoe UI", 18, "bold"),
            fill=module['color']
        )
        
        # Подзаголовок
        card_canvas.create_text(
            150, 150, text=module['subtitle'],
            font=("Segoe UI", 11, "bold"),
            fill=self.colors['text']
        )
        
        # Описание
        card_canvas.create_text(
            150, 200, text=module['desc'],
            font=("Segoe UI", 9),
            fill=self.colors['text_dim'],
            justify='center'
        )
        
        # Формула
        card_canvas.create_text(
            150, 260, text=module['formula'],
            font=("Courier New", 10, "italic"),
            fill=module['color']
        )
        
        # Кнопка запуска
        btn_y = 320
        self.create_animated_button(
            card_canvas, 150, btn_y,
            "▶ ЗАПУСТИТЬ", module['command'],
            module['color']
        )
        
        # Интерактивность
        card_canvas.bind('<Enter>', lambda e, c=card_canvas, col=module['color']: 
                        self.on_card_hover(c, col, True))
        card_canvas.bind('<Leave>', lambda e, c=card_canvas, col=module['color']: 
                        self.on_card_hover(c, col, False))
    
    def create_animated_button(self, canvas, x, y, text, command, color):
        """Создание анимированной кнопки на canvas"""
        btn_width, btn_height = 200, 50
        
        # Тень кнопки
        shadow = canvas.create_rectangle(
            x - btn_width/2 + 3, y - btn_height/2 + 3,
            x + btn_width/2 + 3, y + btn_height/2 + 3,
            fill='#000000', outline='', stipple='gray50',
            tags='button_shadow'
        )
        
        # Фон кнопки
        btn_bg = canvas.create_rectangle(
            x - btn_width/2, y - btn_height/2,
            x + btn_width/2, y + btn_height/2,
            fill=color, outline='white', width=2,
            tags='button_bg'
        )
        
        # Текст кнопки
        btn_text = canvas.create_text(
            x, y, text=text,
            font=("Segoe UI", 12, "bold"),
            fill='white', tags='button_text'
        )
        
        # Привязка событий
        for tag in ['button_bg', 'button_text']:
            canvas.tag_bind(tag, '<Button-1>', lambda e, cmd=command: cmd())
            canvas.tag_bind(tag, '<Enter>', lambda e, c=canvas: c.config(cursor='hand2'))
            canvas.tag_bind(tag, '<Leave>', lambda e, c=canvas: c.config(cursor=''))
    
    def on_card_hover(self, canvas, color, is_hover):
        """Эффект при наведении на карточку"""
        if is_hover:
            canvas.create_rectangle(
                -4, -4, 304, 384,
                outline=color, width=2, stipple='gray25',
                tags='hover_effect'
            )
        else:
            canvas.delete('hover_effect')
    
    def create_footer(self):
        """Создание футера"""
        footer_frame = tk.Frame(self.root, bg=self.colors['bg_dark'])
        footer_frame.place(x=0, y=680, width=1200, height=100)
        
        # Кнопка результатов
        results_canvas = tk.Canvas(
            footer_frame, width=400, height=60,
            bg=self.colors['bg_dark'], highlightthickness=0
        )
        results_canvas.pack(pady=20)
        
        # Градиентная кнопка
        for i in range(400):
            factor = i / 400
            color = self.interpolate_color('#e94560', '#ff6b7a', factor)
            results_canvas.create_line(i, 0, i, 60, fill=color)
        
        # Обводка
        results_canvas.create_rectangle(
            0, 0, 400, 60,
            outline='white', width=3
        )
        
        # Текст
        results_canvas.create_text(
            200, 30, text="📈 ПРОСМОТР РЕЗУЛЬТАТОВ",
            font=("Segoe UI", 14, "bold"),
            fill='white'
        )
        
        # Интерактивность
        results_canvas.bind('<Button-1>', lambda e: self.open_results())
        results_canvas.bind('<Enter>', lambda e: results_canvas.config(cursor='hand2'))
        results_canvas.bind('<Leave>', lambda e: results_canvas.config(cursor=''))
    
    def interpolate_color(self, color1, color2, factor):
        """Интерполяция между цветами"""
        c1 = tuple(int(color1.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))
        c2 = tuple(int(color2.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))
        
        r = int(c1[0] + (c2[0] - c1[0]) * factor)
        g = int(c1[1] + (c2[1] - c1[1]) * factor)
        b = int(c1[2] + (c2[2] - c1[2]) * factor)
        
        return f'#{r:02x}{g:02x}{b:02x}'
    
    def open_reaction_module(self):
        try:
            from module_reaction import ReactionModule
            ReactionModule(tk.Toplevel(self.root))
        except ImportError as e:
            messagebox.showerror("Ошибка", f"Модуль не найден: {e}")
    
    def open_fitts_module(self):
        try:
            from module_fitts import FittsModule
            FittsModule(tk.Toplevel(self.root))
        except ImportError as e:
            messagebox.showerror("Ошибка", f"Модуль не найден: {e}")
    
    def open_hick_module(self):
        try:
            from module_hick import HickModule
            HickModule(tk.Toplevel(self.root))
        except ImportError as e:
            messagebox.showerror("Ошибка", f"Модуль не найден: {e}")
    
    def open_results(self):
        try:
            from results_analyzer import ResultsAnalyzer
            ResultsAnalyzer(tk.Toplevel(self.root))
        except ImportError as e:
            messagebox.showerror("Ошибка", f"Модуль не найден: {e}")


if __name__ == "__main__":
    root = tk.Tk()
    app = EnhancedMainWindow(root)
    root.mainloop()
