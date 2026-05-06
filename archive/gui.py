import time
import threading
import sys
import os
import tkinter as tk
import subprocess
from tkinter import messagebox

CELL_SIZE = 80
BOARD_SIZE = 6

def get_resource_path(relative_path):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), relative_path)

def get_engine_path():
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, 'engine.exe')
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), 'engine.exe')

class OthelloApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Othello 6x6 AI")
        self.root.geometry("500x650")
        
        logo_path = get_resource_path('logo.png')
        try:
            img = tk.PhotoImage(file=logo_path)
            self.root.iconphoto(True, img)
        except:
            pass

        self.engine_path = get_engine_path()
        
        creation_flags = 0
        if sys.platform == "win32":
            creation_flags = subprocess.CREATE_NO_WINDOW

        try:
            self.engine = subprocess.Popen(
                [self.engine_path], 
                stdin=subprocess.PIPE, 
                stdout=subprocess.PIPE,
                text=True,
                creationflags=creation_flags
            )
        except FileNotFoundError:
            messagebox.showerror("Error", "Engine executable not found!")
            self.root.destroy()
            return

        self.last_move = None
        self.is_ai_thinking = False
        self.ai_start_time = 0

        self.setup_menu()

    def setup_menu(self):
        self.menu_frame = tk.Frame(self.root)
        self.menu_frame.pack(expand=True, fill='both')

        tk.Label(self.menu_frame, text="Othello Settings", font=("Arial", 16, "bold")).pack(pady=20)

        tk.Label(self.menu_frame, text="Human Player Color (Black moves first):").pack(pady=5)
        self.human_color_var = tk.IntVar(value=1)
        tk.Radiobutton(self.menu_frame, text="Black", variable=self.human_color_var, value=1).pack()
        tk.Radiobutton(self.menu_frame, text="White", variable=self.human_color_var, value=2).pack()

        tk.Label(self.menu_frame, text="Midgame Search Depth (2-20):").pack(pady=(15, 5))
        self.mid_depth_var = tk.IntVar(value=10)
        tk.Scale(self.menu_frame, variable=self.mid_depth_var, from_=1, to=32, orient=tk.HORIZONTAL).pack()

        tk.Label(self.menu_frame, text="Endgame Perfect Solve Depth (6-30):").pack(pady=(15, 5))
        self.end_depth_var = tk.IntVar(value=18)
        tk.Scale(self.menu_frame, variable=self.end_depth_var, from_=1, to=32, orient=tk.HORIZONTAL).pack()

        tk.Button(self.menu_frame, text="START GAME", font=("Arial", 12, "bold"), bg="green", fg="white", command=self.start_game).pack(pady=30)

    def setup_ui(self):
        self.controls_frame = tk.Frame(self.root)
        self.controls_frame.pack(pady=5)
        
        self.btn_new = tk.Button(self.controls_frame, text="New Game", command=self.new_game, width=15)
        self.btn_new.grid(row=0, column=0, padx=10)
        
        self.btn_undo = tk.Button(self.controls_frame, text="Undo", command=self.undo, width=15)
        self.btn_undo.grid(row=0, column=1, padx=10)
        
        self.status_label = tk.Label(self.root, text="Status", font=("Arial", 12))
        self.status_label.pack()

        self.time_label = tk.Label(self.root, text="", font=("Arial", 12), fg="blue")
        self.time_label.pack()

        self.canvas = tk.Canvas(self.root, width=BOARD_SIZE*CELL_SIZE, height=BOARD_SIZE*CELL_SIZE, bg="#2E8B57")
        self.canvas.pack(pady=10)
        self.canvas.bind("<Button-1>", self.on_click)

    def send_command(self, cmd):
        self.engine.stdin.write(cmd + "\n")
        self.engine.stdin.flush()
        return self.engine.stdout.readline().strip()

    def start_game(self):
        human_color = self.human_color_var.get()
        self.ai_color = 2 if human_color == 1 else 1
        self.mid_depth = self.mid_depth_var.get()
        self.end_depth = self.end_depth_var.get()

        self.menu_frame.destroy()
        self.setup_ui()

        self.last_move = None
        self.is_ai_thinking = False
        self.time_label.config(text="")

        self.send_command(f"INIT {self.ai_color} {self.mid_depth} {self.end_depth}")
        self.update_board()

    def new_game(self): 
        if hasattr(self, 'canvas'):
            self.canvas.destroy()
        if hasattr(self, 'status_label'):
            self.status_label.destroy()
        if hasattr(self, 'time_label'):
            self.time_label.destroy()
        if hasattr(self, 'controls_frame'):
            self.controls_frame.destroy()
        
        self.setup_menu()

    def undo(self):
        if self.is_ai_thinking:
            return
        self.last_move = None
        self.send_command("UNDO")
        self.send_command("UNDO")
        self.time_label.config(text="")
        self.update_board()

    def update_board(self):
        data = self.send_command("SHOW")
        if data.startswith("DATA"):
            parts = data.split()
            current_player = int(parts[1])
            black_count = int(parts[2])
            white_count = int(parts[3])
            
            board_arr = [int(x) for x in parts[5].split(",")]
            valid_moves = []
            if len(parts) > 6 and parts[6] != "NONE":
                valid_moves = [int(x) for x in parts[6].split(",")]

            self.draw_board(board_arr, valid_moves)
            
            status_text = f"Black: {black_count} | White: {white_count} | Turn: {'Black' if current_player == 1 else 'White'}"
            self.status_label.config(text=status_text)
            
            self.root.update_idletasks()

            if current_player == self.ai_color:
                self.root.after(100, self.ai_play)

    def draw_board(self, board_arr, valid_moves):
        self.canvas.delete("all")
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                x0, y0 = c * CELL_SIZE, r * CELL_SIZE
                x1, y1 = x0 + CELL_SIZE, y0 + CELL_SIZE
                self.canvas.create_rectangle(x0, y0, x1, y1, outline="black")
                
                val = board_arr[r * 6 + c]
                cx, cy = x0 + CELL_SIZE/2, y0 + CELL_SIZE/2
                r_oval = CELL_SIZE/2 - 5
                pos = (r + 1) * 8 + (c + 1)
                
                outline_color = "red" if pos == self.last_move else "black"
                width = 3 if pos == self.last_move else 1

                if val == 1:
                    self.canvas.create_oval(cx-r_oval, cy-r_oval, cx+r_oval, cy+r_oval, fill="black", outline=outline_color, width=width)
                elif val == 2:
                    self.canvas.create_oval(cx-r_oval, cy-r_oval, cx+r_oval, cy+r_oval, fill="white", outline=outline_color, width=width)
                
                if pos in valid_moves:
                    self.canvas.create_oval(cx-5, cy-5, cx+5, cy+5, fill="gray")

    def on_click(self, event):
        if self.is_ai_thinking:
            return
        c = event.x // CELL_SIZE
        r = event.y // CELL_SIZE
        if 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE:
            pos = (r + 1) * 8 + (c + 1)
            resp = self.send_command(f"CLICK {pos}")
            if resp == "OK":
                self.last_move = pos
                self.time_label.config(text="")
                self.update_board()

    def update_timer(self):
        if self.is_ai_thinking:
            elapsed = time.time() - self.ai_start_time
            self.time_label.config(text=f"AI Thinking... {elapsed:.1f}s")
            self.root.after(100, self.update_timer)

    def ai_play(self):
        self.is_ai_thinking = True
        self.ai_start_time = time.time()
        self.update_timer()
        threading.Thread(target=self._ai_play_thread, daemon=True).start()

    def _ai_play_thread(self):
        resp = self.send_command("AI_PLAY")
        self.root.after(0, self._ai_play_callback, resp)

    def _ai_play_callback(self, resp):
        self.is_ai_thinking = False
        elapsed = time.time() - self.ai_start_time
        self.time_label.config(text=f"AI Time: {elapsed:.2f}s")

        if resp.startswith("AI_MOVE"):
            parts = resp.split()
            best_move = int(parts[1])
            self.last_move = best_move
            apply_resp = self.send_command(f"APPLY_AI_MOVE {best_move}")
            if apply_resp == "OK":
                self.update_board()
        elif resp == "AI_NOMOVES":
            pass

if __name__ == "__main__":
    root = tk.Tk()
    app = OthelloApp(root)
    root.mainloop()
