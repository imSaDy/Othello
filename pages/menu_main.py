# pages/menu_main.py
import tkinter as tk
import config

class MainMenu(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        tk.Label(self, text="Othello 6x6 Engine", font=("Arial", 24, "bold")).pack(pady=(80, 30))
        tk.Label(self, text="Select Game Mode", font=("Arial", 14)).pack(pady=10)

        btn_width = 20
        font_style = ("Arial", 12)

        tk.Button(self, text=config.MODE_HVSH, font=font_style, width=btn_width,
                  command=lambda: self.controller.show_settings(config.MODE_HVSH)).pack(pady=10)
                  
        tk.Button(self, text=config.MODE_HVSAI, font=font_style, width=btn_width,
                  command=lambda: self.controller.show_settings(config.MODE_HVSAI)).pack(pady=10)
                  
        tk.Button(self, text=config.MODE_AIVSAI, font=font_style, width=btn_width,
                  command=lambda: self.controller.show_settings(config.MODE_AIVSAI)).pack(pady=10)