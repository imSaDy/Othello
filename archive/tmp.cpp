def setup_ui(self):
        # ... [keep header_frame code] ...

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
        # ... [keep canvas code] ...