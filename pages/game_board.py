# pages/game_board.py
import tkinter as tk
import threading
import time
import config

class GameBoard(tk.Frame):
    def __init__(self, parent, controller, engine, match_config):
        super().__init__(parent)
        self.controller = controller
        self.engine = engine
        self.match_config = match_config
        
        self.last_move = None
        self.is_ai_thinking = False
        
        self.setup_ui()
        self.init_engine_match()

    def setup_ui(self):
        # --- HEADER PROFILES ---
        header_frame = tk.Frame(self, bg="#333", padx=10, pady=10)
        header_frame.pack(fill=tk.X)
        
        # Determine Names based on Mode
        black_name, white_name = self.get_player_names()
        
        self.lbl_black = tk.Label(header_frame, text=f"⚫ Black: {black_name}", font=("Arial", 12, "bold"), bg="#333", fg="white")
        self.lbl_black.pack(side=tk.LEFT)
        
        self.lbl_white = tk.Label(header_frame, text=f"⚪ White: {white_name}", font=("Arial", 12, "bold"), bg="#333", fg="white")
        self.lbl_white.pack(side=tk.RIGHT)

        # --- CONTROLS & STATUS ---
        controls = tk.Frame(self)
        controls.pack(pady=5)
        
        tk.Button(controls, text="Quit Match", command=self.controller.show_main_menu, width=12).grid(row=0, column=0, padx=5)
        tk.Button(controls, text="Undo", command=self.undo_move, width=12).grid(row=0, column=1, padx=5)
        
        self.status_label = tk.Label(self, text="Starting...", font=("Arial", 12, "bold"))
        self.status_label.pack()

        # NEW: Dedicated label for AI Stats
        self.ai_stats_label = tk.Label(self, text="AI Eval: --- | Depth: ---", font=("Arial", 10, "italic"), fg="#777")
        self.ai_stats_label.pack()

        self.time_label = tk.Label(self, text="", font=("Arial", 10), fg="blue")
        self.time_label.pack()

        self.canvas = tk.Canvas(self, width=config.BOARD_SIZE*config.CELL_SIZE, height=config.BOARD_SIZE*config.CELL_SIZE, bg=config.COLOR_BOARD)
        self.canvas.pack(pady=10)
        self.canvas.bind("<Button-1>", self.handle_click)

    def get_player_names(self):
        mode = self.match_config["mode"]
        if mode == config.MODE_HVSH:
            return "Human", "Human"
        elif mode == config.MODE_AIVSAI:
            return f"AI (Lv {self.match_config['ai1_level']})", f"AI (Lv {self.match_config['ai2_level']})"
        elif mode == config.MODE_HVSAI:
            human_color = self.match_config["human_color"]
            ai_name = f"AI (Lv {self.match_config['ai_level']})"
            return ("Human", ai_name) if human_color == 1 else (ai_name, "Human")

    def init_engine_match(self):
        self.engine.send_command("INIT 2 10 18") # Dummy values just to trigger reset
        self.refresh_board()

    def refresh_board(self):
        data = self.engine.send_command("SHOW")
        if not data.startswith("DATA"): return
        
        parts = data.split()
        current_player = int(parts[1])
        black_cnt, white_cnt = parts[2], parts[3]
        
        board_arr = [int(x) for x in parts[5].split(",")]
        valid_moves = [int(x) for x in parts[6].split(",")] if len(parts) > 6 and parts[6] != "NONE" else []

        self.draw_canvas(board_arr, valid_moves)
        
        # Highlight whose turn it is in the header
        self.lbl_black.config(fg="yellow" if current_player == 1 else "white")
        self.lbl_white.config(fg="yellow" if current_player == 2 else "white")
        
        self.status_label.config(text=f"Score - Black: {black_cnt} | White: {white_cnt}")
        
        self.check_trigger_ai(current_player)

    def check_trigger_ai(self, current_player):
        is_ai_turn = False
        mode = self.match_config["mode"]
        
        if mode == config.MODE_AIVSAI:
            is_ai_turn = True
        elif mode == config.MODE_HVSAI:
            human_color = self.match_config["human_color"]
            ai_color = 2 if human_color == 1 else 1
            if current_player == ai_color:
                is_ai_turn = True

        if is_ai_turn and not self.is_ai_thinking:
            self.is_ai_thinking = True
            self.time_label.config(text="AI is thinking...")
            threading.Thread(target=self._ai_thread, args=(current_player,), daemon=True).start()

    def _ai_thread(self, current_player):
        start_time = time.time()
        
        if self.match_config["mode"] == config.MODE_AIVSAI:
            level = self.match_config["ai1_level"] if current_player == 1 else self.match_config["ai2_level"]
        else:
            level = self.match_config["ai_level"]

        m_depth, e_depth = config.AI_LEVELS[level]
        
        # Enforce strict integer casting just to be safe
        max_time_ms = int(self.match_config.get("time_limit", 2)) * 1000

        # Send the exact depths AND the time limit dynamically
        cmd_string = f"AI_PLAY {current_player} {m_depth} {e_depth} {max_time_ms}"
        print(f"Sending to Engine: {cmd_string}") # Debugging line
        
        resp = self.engine.send_command(cmd_string)
        elapsed = time.time() - start_time
        
        target_delay_sec = config.MIN_AI_DELAY_MS / 1000.0
        remaining_wait_ms = max(0, int((target_delay_sec - elapsed) * 1000))
            
        self.after(remaining_wait_ms, self._ai_done_callback, resp, elapsed)
        
    def _ai_done_callback(self, resp, actual_calc_time):
        self.is_ai_thinking = False
        self.time_label.config(text=f"Engine Calc Time: {actual_calc_time:.3f}s")

        if resp.startswith("AI_MOVE"):
            parts = resp.split()
            best_move = int(parts[1])
            
            if len(parts) >= 4:
                score = parts[2]
                depth = parts[3]
                self.ai_stats_label.config(text=f"AI Eval: {score} | Depth: {depth}")
            
            self.last_move = best_move
            if self.engine.send_command(f"APPLY_AI_MOVE {best_move}") == "OK":
                self.refresh_board()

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
                
                if pos in valid_moves and not self.is_ai_thinking and self.match_config["mode"] != config.MODE_AIVSAI:
                    self.canvas.create_oval(cx-5, cy-5, cx+5, cy+5, fill=config.COLOR_VALID_MOVE)

    def handle_click(self, event):
        if self.is_ai_thinking or self.match_config["mode"] == config.MODE_AIVSAI: return
        c, r = event.x // config.CELL_SIZE, event.y // config.CELL_SIZE
        if 0 <= r < config.BOARD_SIZE and 0 <= c < config.BOARD_SIZE:
            pos = (r + 1) * 8 + (c + 1)
            if self.engine.send_command(f"CLICK {pos}") == "OK":
                self.last_move = pos
                self.time_label.config(text="")
                self.refresh_board()

    def undo_move(self):
        if self.is_ai_thinking: return
        self.last_move = None
        self.engine.send_command("UNDO")
        if self.match_config["mode"] == config.MODE_HVSAI:
            self.engine.send_command("UNDO")
        self.refresh_board()
    def refresh_board(self):
        data = self.engine.send_command("SHOW")
        if not data.startswith("DATA"): return
        
        parts = data.split()
        current_player = int(parts[1])
        black_cnt = int(parts[2])
        white_cnt = int(parts[3])
        empty_cells = int(parts[4])
        
        board_arr = [int(x) for x in parts[5].split(",")]
        
        # Check for valid moves
        has_moves = len(parts) > 6 and parts[6] != "NONE"
        
        self.draw_canvas(board_arr, [int(x) for x in parts[6].split(",")] if has_moves else [])
        
        self.lbl_black.config(fg="yellow" if current_player == 1 else "white")
        self.lbl_white.config(fg="yellow" if current_player == 2 else "white")
        self.status_label.config(text=f"Score - Black: {black_cnt} | White: {white_cnt}")

        # Game over logic:
        # If no empty cells are left or no moves for the current player
        if empty_cells == 0 or not has_moves:
            # Final check: Does the opponent have a move? 
            # (Because in Othello, one player might not have a move, but the game isn't over)
            # Our C++ engine handles this in check_skip_turn, 
            # so if SHOW returns NONE and the turn doesn't change, the game is truly over.
            if not has_moves:
                # A slight delay so the user can see the final move
                self.after(1500, lambda: self.controller.show_game_over({
                    "black_score": black_cnt,
                    "white_score": white_cnt,
                    "match_config": self.match_config
                }))
                return

        self.check_trigger_ai(current_player)