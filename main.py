# main.py
import tkinter as tk
from engine_proxy import EngineProxy
from utils import get_resource_path
import config

# We will create these page files next!
from pages.menu_main import MainMenu
from pages.menu_settings import SettingsMenu
from pages.game_board import GameBoard

class OthelloApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(config.WINDOW_TITLE)
        self.geometry(config.WINDOW_SIZE)
        
        try:
            self.iconphoto(True, tk.PhotoImage(file=get_resource_path('logo.png')))
        except:
            pass

        self.engine = EngineProxy()
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        self.container = tk.Frame(self)
        self.container.pack(fill="both", expand=True)
        
        self.show_main_menu()

    def show_main_menu(self):
        self._clear_container()
        page = MainMenu(self.container, self)
        page.pack(fill="both", expand=True)

    def show_settings(self, game_mode):
        self._clear_container()
        page = SettingsMenu(self.container, self, game_mode)
        page.pack(fill="both", expand=True)

    def show_game(self, match_config):
        self._clear_container()
        page = GameBoard(self.container, self, self.engine, match_config)
        page.pack(fill="both", expand=True)

    def _clear_container(self):
        for widget in self.container.winfo_children():
            widget.destroy()

    def on_closing(self):
        self.engine.quit()
        self.destroy()
    def show_game_over(self, result_data):
        self._clear_container()
        from pages.game_over import GameOver # ایمپورت در لحظه برای جلوگیری از Circular Import
        page = GameOver(self.container, self, result_data)
        page.pack(fill="both", expand=True)

if __name__ == "__main__":
    app = OthelloApp()
    app.mainloop()