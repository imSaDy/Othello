# pages/menu_settings.py
import tkinter as tk
import config

class SettingsMenu(tk.Frame):
    def __init__(self, parent, controller, game_mode):
        super().__init__(parent)
        self.controller = controller
        self.game_mode = game_mode
        self.match_config = {"mode": game_mode}
        
        tk.Label(self, text=f"Settings: {game_mode}", font=("Arial", 18, "bold")).pack(pady=(20, 10))

        if game_mode == config.MODE_HVSAI:
            self.human_color_var = tk.IntVar(value=1)
            tk.Label(self, text="Human Color (Black moves first):", font=("Arial", 10, "bold")).pack(pady=5)
            
            color_frame = tk.Frame(self)
            color_frame.pack()
            tk.Radiobutton(color_frame, text="Black", variable=self.human_color_var, value=1).pack(side=tk.LEFT, padx=10)
            tk.Radiobutton(color_frame, text="White", variable=self.human_color_var, value=2).pack(side=tk.LEFT, padx=10)

            self.ai_level_var = tk.IntVar(value=10)
            self.create_labeled_slider("AI Difficulty Level (1-20):", self.ai_level_var)

        elif game_mode == config.MODE_AIVSAI:
            self.ai1_level = tk.IntVar(value=10)
            self.create_labeled_slider("AI 1 (Black) Level:", self.ai1_level, fg_color="purple")

            self.ai2_level = tk.IntVar(value=15)
            self.create_labeled_slider("AI 2 (White) Level:", self.ai2_level, fg_color="blue")

        # Shared Time Limit Setting
        if game_mode in [config.MODE_HVSAI, config.MODE_AIVSAI]:
            self.time_limit_var = tk.IntVar(value=2)
            tk.Label(self, text="Max AI Thinking Time (Seconds):", font=("Arial", 10, "bold"), fg="darkred").pack(pady=(25, 0))
            tk.Scale(self, variable=self.time_limit_var, from_=1, to=300, orient=tk.HORIZONTAL, length=300).pack()

        tk.Button(self, text="START MATCH", font=("Arial", 12, "bold"), bg="green", fg="white", 
                  command=self.start_match, width=20).pack(pady=30)
        tk.Button(self, text="Back to Menu", command=self.controller.show_main_menu).pack()

    def create_labeled_slider(self, title_text, variable, fg_color="black"):
        """Helper method to generate a slider with nicely spaced category labels underneath."""
        container = tk.Frame(self)
        container.pack(pady=(15, 0))
        
        tk.Label(container, text=title_text, font=("Arial", 10, "bold"), fg=fg_color).pack()
        
        # MAKE SURE 'to' IS SET TO 20 HERE
        tk.Scale(container, variable=variable, from_=1, to=20, orient=tk.HORIZONTAL, length=320).pack()
        
        # The labels frame underneath
        lbl_container = tk.Frame(container, width=320)
        lbl_container.pack(fill=tk.X)
        
        # 5 labels to distribute evenly across the 20 levels
        labels = ["Weak", "Beginner", "Inter.", "Advanced", "Master"]
        for text in labels:
            tk.Label(lbl_container, text=text, font=("Arial", 8), fg="#666").pack(side=tk.LEFT, expand=True)
    def start_match(self):
        if self.game_mode == config.MODE_HVSAI:
            self.match_config["human_color"] = self.human_color_var.get()
            self.match_config["ai_level"] = self.ai_level_var.get()
            self.match_config["time_limit"] = self.time_limit_var.get()
        elif self.game_mode == config.MODE_AIVSAI:
            self.match_config["ai1_level"] = self.ai1_level.get()
            self.match_config["ai2_level"] = self.ai2_level.get()
            self.match_config["time_limit"] = self.time_limit_var.get()
            
        self.controller.show_game(self.match_config)