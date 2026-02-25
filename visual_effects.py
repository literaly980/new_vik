"""
Модуль визуальных эффектов для ПП Тренажера
"""
import tkinter as tk
from tkinter import Canvas
import math

class AnimatedButton(tk.Canvas):
    """Кнопка с анимацией и эффектами"""
    def __init__(self, parent, text, command, width=200, height=60, 
                 bg_color='#4CAF50', hover_color='#66BB6A', **kwargs):
        super().__init__(parent, width=width, height=height, 
                        highlightthickness=0, bg=parent['bg'])
        
        self.text = text
        self.command = command
        self.bg_color = bg_color
        self.hover_color = hover_color
        self.width = width
        self.height = height
        self.is_hovered = False
        self.animation_offset = 0
        
        self.draw_button()
        self.bind('<Enter>', self.on_enter)
        self.bind('<Leave>', self.on_leave)
        self.bind('<Button-1>', self.on_click)
        
    def draw_button(self):
        self.delete('all')
        
        # Тень
        shadow_offset = 4 if not self.is_hovered else 2
        self.create_rectangle(
            shadow_offset, shadow_offset, 
            self.width + shadow_offset, self.height + shadow_offset,
            fill='#000000', outline='', stipple='gray50'
        )
        
        # Основная кнопка с градиентом (имитация)
        color = self.hover_color if self.is_hovered else self.bg_color
        
        # Создаем эффект градиента через несколько прямоугольников
        steps = 20
        for i in range(steps):
            y1 = i * (self.height / steps)
            y2 = (i + 1) * (self.height / steps)
            
            # Вычисляем цвет для градиента
            factor = i / steps
            gradient_color = self.interpolate_color(color, '#ffffff', factor * 0.3)
            
            self.create_rectangle(
                0, y1, self.width, y2,
                fill=gradient_color, outline=''
            )
        
        # Обводка
        self.create_rectangle(
            0, 0, self.width, self.height,
            outline='#ffffff' if self.is_hovered else color,
            width=3 if self.is_hovered else 1
        )
        
        # Текст
        self.create_text(
            self.width / 2, self.height / 2,
            text=self.text, fill='white',
            font=('Segoe UI', 12, 'bold')
        )
        
        # Эффект свечения при наведении
        if self.is_hovered:
            self.create_rectangle(
                -2, -2, self.width + 2, self.height + 2,
                outline=color, width=2, stipple='gray50'
            )
    
    def interpolate_color(self, color1, color2, factor):
        """Интерполяция между двумя цветами"""
        c1 = self.hex_to_rgb(color1)
        c2 = self.hex_to_rgb(color2)
        
        r = int(c1[0] + (c2[0] - c1[0]) * factor)
        g = int(c1[1] + (c2[1] - c1[1]) * factor)
        b = int(c1[2] + (c2[2] - c1[2]) * factor)
        
        return f'#{r:02x}{g:02x}{b:02x}'
    
    def hex_to_rgb(self, hex_color):
        """Конвертация HEX в RGB"""
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    
    def on_enter(self, event):
        self.is_hovered = True
        self.draw_button()
        self.config(cursor='hand2')
    
    def on_leave(self, event):
        self.is_hovered = False
        self.draw_button()
        self.config(cursor='')
    
    def on_click(self, event):
        if self.command:
            self.command()


class ParticleEffect:
    """Эффект частиц для фона"""
    def __init__(self, canvas, num_particles=30):
        self.canvas = canvas
        self.particles = []
        self.width = canvas.winfo_reqwidth()
        self.height = canvas.winfo_reqheight()
        
        for _ in range(num_particles):
            self.particles.append(self.create_particle())
        
        self.animate()
    
    def create_particle(self):
        import random
        return {
            'x': random.randint(0, self.width),
            'y': random.randint(0, self.height),
            'vx': random.uniform(-0.5, 0.5),
            'vy': random.uniform(-0.5, 0.5),
            'size': random.randint(2, 5),
            'id': None
        }
    
    def animate(self):
        self.canvas.delete('particle')
        
        for particle in self.particles:
            # Обновление позиции
            particle['x'] += particle['vx']
            particle['y'] += particle['vy']
            
            # Отскок от границ
            if particle['x'] < 0 or particle['x'] > self.width:
                particle['vx'] *= -1
            if particle['y'] < 0 or particle['y'] > self.height:
                particle['vy'] *= -1
            
            # Рисование
            self.canvas.create_oval(
                particle['x'], particle['y'],
                particle['x'] + particle['size'],
                particle['y'] + particle['size'],
                fill='#ffffff', outline='', stipple='gray50',
                tags='particle'
            )
        
        self.canvas.after(50, self.animate)


class ProgressBar(tk.Canvas):
    """Анимированный прогресс-бар"""
    def __init__(self, parent, width=400, height=30, bg_color='#2c3e50', 
                 fill_color='#3498db', **kwargs):
        super().__init__(parent, width=width, height=height,
                        highlightthickness=0, bg=parent['bg'])
        
        self.width = width
        self.height = height
        self.bg_color = bg_color
        self.fill_color = fill_color
        self.progress = 0
        self.target_progress = 0
        
        self.draw()
    
    def draw(self):
        self.delete('all')
        
        # Фон
        self.create_rectangle(
            0, 0, self.width, self.height,
            fill=self.bg_color, outline='#34495e', width=2
        )
        
        # Заполнение
        if self.progress > 0:
            fill_width = (self.progress / 100) * self.width
            
            # Градиент для заполнения
            steps = 10
            for i in range(steps):
                x1 = i * (fill_width / steps)
                x2 = (i + 1) * (fill_width / steps)
                
                factor = i / steps
                color = self.interpolate_color(self.fill_color, '#ffffff', factor * 0.2)
                
                self.create_rectangle(
                    x1, 0, x2, self.height,
                    fill=color, outline=''
                )
            
            # Блик
            self.create_rectangle(
                0, 0, fill_width, self.height / 3,
                fill='#ffffff', outline='', stipple='gray25'
            )
        
        # Текст
        self.create_text(
            self.width / 2, self.height / 2,
            text=f'{int(self.progress)}%',
            fill='white', font=('Segoe UI', 10, 'bold')
        )
    
    def interpolate_color(self, color1, color2, factor):
        """Интерполяция цветов"""
        c1 = tuple(int(color1.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))
        c2 = tuple(int(color2.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))
        
        r = int(c1[0] + (c2[0] - c1[0]) * factor)
        g = int(c1[1] + (c2[1] - c1[1]) * factor)
        b = int(c1[2] + (c2[2] - c1[2]) * factor)
        
        return f'#{r:02x}{g:02x}{b:02x}'
    
    def set_progress(self, value):
        """Установка прогресса с анимацией"""
        self.target_progress = max(0, min(100, value))
        self.animate_progress()
    
    def animate_progress(self):
        """Плавная анимация прогресса"""
        if abs(self.progress - self.target_progress) > 0.5:
            diff = self.target_progress - self.progress
            self.progress += diff * 0.1
            self.draw()
            self.after(20, self.animate_progress)
        else:
            self.progress = self.target_progress
            self.draw()


class GlowText:
    """Текст с эффектом свечения"""
    @staticmethod
    def create(canvas, x, y, text, color='#00ff00', font=('Segoe UI', 24, 'bold')):
        # Создаем несколько слоев для эффекта свечения
        for offset in range(5, 0, -1):
            alpha = 255 - (offset * 40)
            glow_color = f'#{alpha:02x}{alpha:02x}{alpha:02x}'
            
            canvas.create_text(
                x, y, text=text,
                fill=glow_color, font=font,
                tags='glow'
            )
        
        # Основной текст
        return canvas.create_text(
            x, y, text=text,
            fill=color, font=font
        )


class PulsingCircle:
    """Пульсирующий круг"""
    def __init__(self, canvas, x, y, max_radius=50, color='#ff0000'):
        self.canvas = canvas
        self.x = x
        self.y = y
        self.max_radius = max_radius
        self.color = color
        self.radius = 0
        self.growing = True
        self.circles = []
        
        self.animate()
    
    def animate(self):
        # Удаляем старые круги
        for circle in self.circles:
            self.canvas.delete(circle)
        self.circles.clear()
        
        # Изменяем радиус
        if self.growing:
            self.radius += 2
            if self.radius >= self.max_radius:
                self.growing = False
        else:
            self.radius -= 2
            if self.radius <= 0:
                self.growing = True
        
        # Рисуем несколько кругов для эффекта
        for i in range(3):
            r = self.radius - (i * 10)
            if r > 0:
                circle = self.canvas.create_oval(
                    self.x - r, self.y - r,
                    self.x + r, self.y + r,
                    outline=self.color, width=3 - i,
                    tags='pulse'
                )
                self.circles.append(circle)
        
        self.canvas.after(50, self.animate)
