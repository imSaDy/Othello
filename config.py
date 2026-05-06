# config.py

CELL_SIZE = 80
BOARD_SIZE = 6
WINDOW_TITLE = "Othello 6x6 AI"
WINDOW_SIZE = "500x700" 

COLOR_BOARD = "#2E8B57"
COLOR_VALID_MOVE = "gray"
COLOR_LAST_MOVE = "red"

# Game Modes
MODE_HVSH = "Human vs Human"
MODE_HVSAI = "Human vs AI"
MODE_AIVSAI = "AI vs AI"

# AI Timing
MIN_AI_DELAY_MS = 1000

# Mapping AI Levels (1 to 20) -> (mid_depth, end_depth)
AI_LEVELS = {
    1:  (1, 20),    # Very Weak
    2:  (2, 6),   
    3:  (3, 8),   
    4:  (4, 10),   # Beginner
    5:  (5, 12),  
    6:  (6, 14),  
    7:  (7, 15),  
    8:  (8, 16),   # Intermediate
    9:  (10, 17),  
    10: (12, 18),  
    11: (14, 19),  
    12: (16, 20),  # Advanced
    13: (18, 20),  
    14: (20, 21), 
    15: (22, 21), 
    16: (24, 22),  # Expert
    17: (26, 22), 
    18: (28, 22), 
    19: (30, 22), 
    20: (32, 22)   # Master (Infinite midgame search, precise endgame solver)
}