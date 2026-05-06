# board_ui.py
import tkinter as tk
from tkinter import messagebox
import threading
import time
import config
from utils import get_resource_path

class OthelloUI:
    def __init__(self, root, engine):
        self.root = root
        self.engine = engine
        
        # State variables
        self.ai_color = None
        self.last_move = None
        self.is_ai_thinking = False
        self.ai_start_time = 0
        
        self.setup_main_window()
        self.show_menu()

    def setup_main_window(self):
        self.root.title(config.WINDOW_TITLE)
        self.root.geometry(config.WINDOW_SIZE)
        
        logo_path = get_resource_path('logo.png')
        try:
            img = tk.PhotoImage(file=logo_path)
            self.root.iconphoto(True, img)
        except:
            pass

    def show_menu(self):
        self.menu_frame = tk.Frame(self.root)
        self.menu_frame.pack(expand=True, fill='both')

        tk.Label(self.menu_frame, text="Othello Settings", font=("Arial", 16, "bold")).pack(pady=20)

        tk.Label(self.menu_frame, text="Human Color (Black moves first):").pack(pady=5)
        self.human_color_var = tk.IntVar(value=1)
        tk.Radiobutton(self.menu_frame, text="Black", variable=self.human_color_var, value=1).pack()
        tk.Radiobutton(self.menu_frame, text="White", variable=self.human_color_var, value=2).pack()

        tk.Label(self.menu_frame, text="Midgame Depth:").pack(pady=(15, 5))
        self.mid_depth_var = tk.IntVar(value=10)
        tk.Scale(self.menu_frame, variable=self.mid_depth_var, from_=1, to=32, orient=tk.HORIZONTAL).pack()

        tk.Label(self.menu_frame, text="Endgame Depth:").pack(pady=(15, 5))
        self.end_depth_var = tk.IntVar(value=18)
        tk.Scale(self.menu_frame, variable=self.end_depth_var, from_=1, to=32, orient=tk.HORIZONTAL).pack()

        tk.Button(self.menu_frame, text="START GAME", font=("Arial", 12, "bold"), 
                  bg="green", fg="white", command=self.start_game).pack(pady=30)

    def start_game(self):
        human_color = self.human_color_var.get()
        self.ai_color = 2 if human_color == 1 else 1
        
        mid_d = self.mid_depth_var.get()
        end_d = self.end_depth_var.get()

        self.menu_frame.destroy()
        self.setup_game_ui()

        # Initialize engine state
        self.engine.send_command(f"INIT {self.ai_color} {mid_d} {end_d}")
        self.refresh_board()

    def setup_game_ui(self):
        self.controls_frame = tk.Frame(self.root)
        self.controls_frame.pack(pady=5)
        
        tk.Button(self.controls_frame, text="New Game", command=self.reset_to_menu, width=15).grid(row=0, column=0, padx=10)
        tk.Button(self.controls_frame, text="Undo", command=self.undo_move, width=15).grid(row=0, column=1, padx=10)
        
        self.status_label = tk.Label(self.root, text="Status", font=("Arial", 12))
        self.status_label.pack()

        self.time_label = tk.Label(self.root, text="", font=("Arial", 12), fg="blue")
        self.time_label.pack()

        self.canvas = tk.Canvas(self.root, width=config.BOARD_SIZE*config.CELL_SIZE, 
                                height=config.BOARD_SIZE*config.CELL_SIZE, bg=config.COLOR_BOARD)
        self.canvas.pack(pady=10)
        self.canvas.bind("<Button-1>", self.handle_click)

    def refresh_board(self):
        data = self.engine.send_command("SHOW")
        if not data.startswith("DATA"): return
        
        parts = data.split()
        current_player = int(parts[1])
        black_cnt, white_cnt = parts[2], parts[3]
        
        board_arr = [int(x) for x in parts[5].split(",")]
        valid_moves = [int(x) for x in parts[6].split(",")] if len(parts) > 6 and parts[6] != "NONE" else []

        self.draw_canvas(board_arr, valid_moves)
        self.status_label.config(text=f"Black: {black_cnt} | White: {white_cnt} | Turn: {'Black' if current_player == 1 else 'White'}")
        
        if current_player == self.ai_color:
            self.root.after(100, self.trigger_ai)

    def draw_canvas(self, board_arr, valid_moves):
        self.canvas.delete("all")
        for r in range(config.BOARD_SIZE):
            for c in range(config.BOARD_SIZE):
                x0, y0 = c * config.CELL_SIZE, r * config.CELL_SIZE
                x1, y1 = x0 + config.CELL_SIZE, y0 + config.CELL_SIZE
                self.canvas.create_rectangle(x0, y0, x1, y1, outline="black")
                
                val = board_arr[r * config.BOARD_SIZE + c]
                cx, cy = x0 + config.CELL_SIZE/2, y0 + config.CELL_SIZE/2
                r_disc = config.CELL_SIZE/2 - 5
                pos = (r + 1) * 8 + (c + 1)
                
                color = "black" if val == 1 else "white" if val == 2 else None
                if color:
                    outline = config.COLOR_LAST_MOVE if pos == self.last_move else "black"
                    width = 3 if pos == self.last_move else 1
                    self.canvas.create_oval(cx-r_disc, cy-r_disc, cx+r_disc, cy+r_disc, fill=color, outline=outline, width=width)
                
                if pos in valid_moves:
                    self.canvas.create_oval(cx-5, cy-5, cx+5, cy+5, fill=config.COLOR_VALID_MOVE)

    def handle_click(self, event):
        if self.is_ai_thinking: return
        c, r = event.x // config.CELL_SIZE, event.y // config.CELL_SIZE
        if 0 <= r < config.BOARD_SIZE and 0 <= c < config.BOARD_SIZE:
            pos = (r + 1) * 8 + (c + 1)
            if self.engine.send_command(f"CLICK {pos}") == "OK":
                self.last_move = pos
                self.time_label.config(text="")
                self.refresh_board()

    def trigger_ai(self):
        self.is_ai_thinking = True
        self.ai_start_time = time.time()
        self.update_timer_label()
        threading.Thread(target=self._ai_thread, daemon=True).start()

    def _ai_thread(self):
        resp = self.engine.send_command("AI_PLAY")
        self.root.after(0, self._ai_done_callback, resp)

    def _ai_done_callback(self, resp):
        self.is_ai_thinking = False
        elapsed = time.time() - self.ai_start_time
        self.time_label.config(text=f"AI Time: {elapsed:.2f}s")

        if resp.startswith("AI_MOVE"):
            best_move = int(resp.split()[1])
            self.last_move = best_move
            if self.engine.send_command(f"APPLY_AI_MOVE {best_move}") == "OK":
                self.refresh_board()

    def update_timer_label(self):
        if self.is_ai_thinking:
            elapsed = time.time() - self.ai_start_time
            self.time_label.config(text=f"AI Thinking... {elapsed:.1f}s")
            self.root.after(100, self.update_timer_label)

    def undo_move(self):
        if self.is_ai_thinking: return
        self.last_move = None
        self.engine.send_command("UNDO")
        self.engine.send_command("UNDO")
        self.refresh_board()

    def reset_to_menu(self):
        for widget in [self.canvas, self.status_label, self.time_label, self.controls_frame]:
            widget.destroy()
        self.show_menu()