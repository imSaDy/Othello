# pages/game_over.py
import tkinter as tk
import config

class GameOver(tk.Frame):
    def __init__(self, parent, controller, result_data):
        super().__init__(parent)
        self.controller = controller
        self.result_data = result_data # Includes scores and previous match settings
        
        tk.Label(self, text="Game Over", font=("Arial", 25, "bold"), fg="darkred").pack(pady=40)

        # Determine winner
        b_score = result_data['black_score']
        w_score = result_data['white_score']
        
        if b_score > w_score:
            winner_text = "Winner: Black ⚫"
        elif w_score > b_score:
            winner_text = "Winner: White ⚪"
        else:
            winner_text = "It's a Draw! 🤝"

        tk.Label(self, text=winner_text, font=("Arial", 18, "bold")).pack(pady=10)
        tk.Label(self, text=f"Black: {b_score}  |  White: {w_score}", font=("Arial", 14)).pack(pady=5)

        # Buttons
        btn_frame = tk.Frame(self)
        btn_frame.pack(pady=40)

        # Restart with the same settings
        tk.Button(btn_frame, text="Play Again", font=("Arial", 12), bg="green", fg="white", width=15,
                  command=lambda: self.controller.show_game(result_data['match_config'])).grid(row=0, column=0, padx=10)

        # Return to main menu
        tk.Button(btn_frame, text="Main Menu", font=("Arial", 12), bg="gray", fg="white", width=15,
                  command=self.controller.show_main_menu).grid(row=0, column=1, padx=10)