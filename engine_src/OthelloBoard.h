#ifndef OTHELLO_BOARD_H
#define OTHELLO_BOARD_H

#include "Constants.h"
#include <vector>

extern uint64_t ZOBRIST_BLACK[64];
extern uint64_t ZOBRIST_WHITE[64];
extern uint64_t ZOBRIST_BLACK_TURN;

void init_zobrist();

class OthelloBoard {
public:
    uint64_t black_board;
    uint64_t white_board;
    uint64_t PLAYABLE_MASK;

    int current_player;
    int empty_cells;
    
    uint64_t hash_key; 

    std::vector<GameState> history;

    OthelloBoard();
    void reset_game();
    void save_state();
    void restore_state();
    
    bool make_move_bitboard(int pos, uint64_t& P, uint64_t& O); 
    uint64_t get_valid_moves_mask(uint64_t P, uint64_t O) const;
    int get_board_at(int pos) const;
    void check_skip_turn();
    
    uint64_t compute_hash() const; 
};

#endif
