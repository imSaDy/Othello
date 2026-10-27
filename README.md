# Othello 6×6

An Othello (Reversi) game on a 6×6 board, with a search engine written in C++ and a desktop interface in Python (Tkinter). You can play against another person, against the engine, or watch two engines play each other.

## Engine

The engine keeps each side's discs in a 64-bit bitboard and generates moves with bit operations. It searches with minimax and alpha-beta pruning, using iterative deepening so it always has a move ready when its time limit runs out. A transposition table with Zobrist hashing stores positions it has already evaluated.

In the middlegame, positions are scored with a table of square weights. Once few enough empty squares remain, the engine stops using the weights and searches to the end of the game, scoring by final disc count.

Difficulty goes from level 1 to 20. Each level sets two numbers in `config.py`: the search depth in the middlegame, and the number of empty squares at which the engine switches to the exact endgame search (at most 22). During a game the interface shows the engine's evaluation and the depth it reached.

The Python interface starts the engine as a separate process and sends it commands over standard input and output (`engine_proxy.py`).

## Layout

```
engine_src/       C++ engine (board, search, command loop)
pages/            Tkinter screens: menu, settings, board, game over
board_ui.py       earlier single-window interface, not used by main.py
engine_proxy.py   starts the engine and talks to it
config.py         board size, colours, difficulty levels
main.py           entry point
archive/          older experiments, not used by the game
```

## Building and running

Compile the engine next to `main.py`, then start the interface:

```sh
g++ -O3 engine_src/main.cpp engine_src/OthelloBoard.cpp engine_src/OthelloAI.cpp -o engine
python main.py
```

On Windows, name the output `engine.exe`. `build.ps1` does both steps on Windows and packages the game with PyInstaller into `dist/main/`.
