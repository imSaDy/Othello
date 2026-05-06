#ifndef OTHELLO_AI_H
#define OTHELLO_AI_H

#include "OthelloBoard.h"
#include <chrono>
#include <vector>

const uint8_t TT_EXACT = 0;
const uint8_t TT_LOWERBOUND = 1;
const uint8_t TT_UPPERBOUND = 2;

struct TTEntry {
    uint64_t key;
    int value;
    int depth;
    uint8_t flag;
};

class OthelloAI {
public:
    int ai_player_color;
    int mid_depth;
    int end_depth;
    int max_time_ms;

    int TT_SIZE; 
    std::vector<TTEntry> transposition_table;

    std::chrono::steady_clock::time_point search_end_time;
    bool time_out;
    int nodes_searched;

    OthelloAI(int color = WHITE, int mid_d = 10, int end_d = 18, int max_time = 17000);
    int evaluate(uint64_t ai_board, uint64_t opp_board) const;
    int minimax(OthelloBoard& board, uint64_t P, uint64_t O, int depth, int alpha, int beta, bool is_ai_turn);
// Add "int &max_depth_out" to the end
    int get_best_move(OthelloBoard& board, int &best_score_out, int &max_depth_out);
    void clear_tt();
    int probe_tt(uint64_t key, int depth, int alpha, int beta, bool& should_return);
    void record_tt(uint64_t key, int depth, int value, uint8_t flag);
};

#endif
