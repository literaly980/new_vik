import tkinter as tk
from tkinter import messagebox

# Попытка использовать улучшенную версию
try:
    from main_enhanced import EnhancedMainWindow as MainWindow
    ENHANCED_MODE = True
except ImportError:
    ENHANCED_MODE = False
    
    # Fallback на базовую версию
    class MainWindow:
        def __init__(self, root):
            self.root = root
            self.root.title("ПП Тренажер - Профессиональная версия")
            self.root.geometry("900x700")
            self.root.resizable(False, False)
            
            # Цветовая схема
            self.colors = {
                'bg': '#1a1a2e',
                'secondary': '#16213e',
                'accent1': '#0f3460',
                'accent2': '#533483',
                'text': '#eaeaea',
                'highlight': '#e94560',
                'success': '#00d9ff',
                'warning': '#ffa500',
                'info': '#7b68ee'
            }
            
            self.root.configure(bg=self.colors['bg'])
            
            self.create_gradient_background()
            self.create_header()
            self.create_module_cards()
            self.create_footer()
        
        def create_gradient_background(self):
            canvas = tk.Canvas(self.root, width=900, height=700, 
                              bg=self.colors['bg'], highlightthickness=0)
            canvas.place(x=0, y=0)
            
            canvas.create_oval(-50, -50, 250, 250, fill=self.colors['accent2'], 
                              outline='', stipple='gray50')
            canvas.create_oval(700, 500, 1000, 800, fill=self.colors['accent1'], 
                              outline='', stipple='gray50')
        
        def create_header(self):
            header_frame = tk.Frame(self.root, bg=self.colors['bg'])
            header_frame.place(x=50, y=30, width=800, height=120)
            
            title = tk.Label(header_frame, 
                            text="🧠 ПП ТРЕНАЖЕР",
                            font=("Segoe UI", 32, "bold"),
                            fg=self.colors['success'],
                            bg=self.colors['bg'])
            title.pack()
            
            subtitle = tk.Label(header_frame,
                               text="Исследование характеристик реакции пользователя",
                               font=("Segoe UI", 12),
                               fg=self.colors['text'],
                               bg=self.colors['bg'])
            subtitle.pack(pady=5)
            
            separator = tk.Frame(header_frame, height=2, bg=self.colors['success'])
            separator.pack(fill='x', pady=10)
        
        def create_module_cards(self):
            cards_frame = tk.Frame(self.root, bg=self.colors['bg'])
            cards_frame.place(x=50, y=180, width=800, height=420)
            
            modules = [
                {
                    'title': '📊 Работа №1',
                    'subtitle': 'Простая и сложная реакция',
                    'desc': 'Измерение латентного периода\nи времени реакции выбора',
                    'color': '#00d9ff',
                    'command': self.open_reaction_module
                },
                {
                    'title': '🎯 Работа №2',
                    'subtitle': 'Закон Фитса',
                    'desc': 'Зависимость времени от\nрасстояния и размера объекта',
                    'color': '#7b68ee',
                    'command': self.open_fitts_module
                },
                {
                    'title': '🧩 Работа №3',
                    'subtitle': 'Закон Хика',
                    'desc': 'Влияние количества вариантов\nна скорость выбора',
                    'color': '#ffa500',
                    'command': self.open_hick_module
                }
            ]
            
            for i, module in enumerate(modules):
                self.create_card(cards_frame, module, i)
        
        def create_card(self, parent, module, index):
            card = tk.Frame(parent, bg=self.colors['secondary'], 
                           highlightbackground=module['color'],
                           highlightthickness=2)
            card.place(x=20 + (index * 260), y=20, width=240, height=320)
            
            title = tk.Label(card, text=module['title'],
                            font=("Segoe UI", 18, "bold"),
                            fg=module['color'],
                            bg=self.colors['secondary'])
            title.pack(pady=15)
            
            subtitle = tk.Label(card, text=module['subtitle'],
                               font=("Segoe UI", 11, "bold"),
                               fg=self.colors['text'],
                               bg=self.colors['secondary'])
            subtitle.pack(pady=5)
            
            desc = tk.Label(card, text=module['desc'],
                           font=("Segoe UI", 9),
                           fg='#aaaaaa',
                           bg=self.colors['secondary'],
                           justify='center')
            desc.pack(pady=10)
            
            btn = tk.Button(card, text="▶ ЗАПУСТИТЬ",
                           font=("Segoe UI", 10, "bold"),
                           fg='white',
                           bg=module['color'],
                           activebackground=module['color'],
                           activeforeground='white',
                           relief='flat',
                           cursor='hand2',
                           command=module['command'])
            btn.place(x=40, y=250, width=160, height=45)
            
            btn.bind('<Enter>', lambda e, c=module['color']: e.widget.config(bg=c))
            btn.bind('<Leave>', lambda e, c=module['color']: e.widget.config(bg=c))
        
        def create_footer(self):
            footer_frame = tk.Frame(self.root, bg=self.colors['bg'])
            footer_frame.place(x=50, y=620, width=800, height=60)
            
            results_btn = tk.Button(footer_frame, 
                                   text="📈 ПРОСМОТР РЕЗУЛЬТАТОВ",
                                   font=("Segoe UI", 12, "bold"),
                                   fg='white',
                                   bg=self.colors['highlight'],
                                   activebackground=self.colors['highlight'],
                                   activeforeground='white',
                                   relief='flat',
                                   cursor='hand2',
                                   command=self.open_results)
            results_btn.place(x=250, y=10, width=300, height=45)
            
            results_btn.bind('<Enter>', lambda e: e.widget.config(bg='#ff5577'))
            results_btn.bind('<Leave>', lambda e: e.widget.config(bg=self.colors['highlight']))
        
        def open_reaction_module(self):
            try:
                # Попытка использовать улучшенную версию
                try:
                    from module_reaction_enhanced import ReactionModuleEnhanced
                    ReactionModuleEnhanced(tk.Toplevel(self.root))
                except ImportError:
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
    app = MainWindow(root)
    
    if ENHANCED_MODE:
        print("✨ Запущена PREMIUM версия с максимальными визуальными эффектами!")
    else:
        print("✓ Запущена стандартная версия")
    
    root.mainloop()
