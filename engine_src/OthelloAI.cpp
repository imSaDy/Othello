#include "OthelloAI.h"
#include "Constants.h"
#include <algorithm>
#include <iostream>

using namespace std; 

extern uint64_t ZOBRIST_BLACK[64];
extern uint64_t ZOBRIST_WHITE[64];
extern uint64_t ZOBRIST_BLACK_TURN;

struct MoveNode {
    int pos;
    int score;
};

OthelloAI::OthelloAI(int color, int mid_depth, int end_depth, int max_time)
    : ai_player_color(color), mid_depth(mid_depth), end_depth(end_depth), max_time_ms(max_time) {
    TT_SIZE = 1048576; 
    transposition_table.resize(TT_SIZE, {0, 0, -1, 0});
}

void OthelloAI::clear_tt() {
    for (int i = 0; i < TT_SIZE; i++) {
        transposition_table[i].key = 0;
        transposition_table[i].depth = -1;
    }
}

int OthelloAI::probe_tt(uint64_t key, int depth, int alpha, int beta, bool& should_return) {
    should_return = false;
    TTEntry& entry = transposition_table[key % TT_SIZE];
    
    if (entry.key == key && entry.depth >= depth) {
        should_return = true;
        if (entry.flag == TT_EXACT) return entry.value;
        if (entry.flag == TT_LOWERBOUND && entry.value >= beta) return entry.value;
        if (entry.flag == TT_UPPERBOUND && entry.value <= alpha) return entry.value;
        should_return = false;
    }
    return 0;
}

void OthelloAI::record_tt(uint64_t key, int depth, int value, uint8_t flag) {
    TTEntry& entry = transposition_table[key % TT_SIZE];
    if (entry.depth <= depth) {
        entry.key = key;
        entry.value = value;
        entry.depth = depth;
        entry.flag = flag;
    }
}

int OthelloAI::evaluate(uint64_t P, uint64_t O) const {
    int score = 0;
    uint64_t p_temp = P;
    while (p_temp) {
        int pos = __builtin_ctzll(p_temp);
        score += WEIGHTS[pos];
        p_temp &= (p_temp - 1);
    }
    uint64_t o_temp = O;
    while (o_temp) {
        int pos = __builtin_ctzll(o_temp);
        score -= WEIGHTS[pos];
        o_temp &= (o_temp - 1);
    }
    return score;
}

int OthelloAI::minimax(OthelloBoard& board, uint64_t P, uint64_t O, int depth, int alpha, int beta, bool is_ai_turn) {
    if (time_out) return 0;

    nodes_searched++;
    
    // Check the clock every 4000 nodes. Resetting the counter ensures we never "miss" a check.
    if (nodes_searched >= 4000) {
        nodes_searched = 0; // Reset counter
        if (chrono::steady_clock::now() >= search_end_time) {
            time_out = true;
            return 0;
        }
    }

    uint64_t hash_key = 0;
    uint64_t b = (ai_player_color == BLACK) ? (is_ai_turn ? P : O) : (is_ai_turn ? O : P);
    uint64_t w = (ai_player_color == WHITE) ? (is_ai_turn ? P : O) : (is_ai_turn ? O : P);
    
    uint64_t temp_b = b;
    while(temp_b) { hash_key ^= ZOBRIST_BLACK[__builtin_ctzll(temp_b)]; temp_b &= (temp_b - 1); }
    uint64_t temp_w = w;
    while(temp_w) { hash_key ^= ZOBRIST_WHITE[__builtin_ctzll(temp_w)]; temp_w &= (temp_w - 1); }
    
    bool is_black_turn = (ai_player_color == BLACK && is_ai_turn) || (ai_player_color == WHITE && !is_ai_turn);
    if (is_black_turn) hash_key ^= ZOBRIST_BLACK_TURN;

    bool should_return = false;
    int tt_val = probe_tt(hash_key, depth, alpha, beta, should_return);
    if (should_return) return tt_val;

    int orig_alpha = alpha;
    int orig_beta = beta;

    if (depth == 0 || board.empty_cells == 0) {
        uint64_t ai_board = is_ai_turn ? P : O;
        uint64_t opp_board = is_ai_turn ? O : P;
        int eval_score;

        if (board.empty_cells == 0) {
            int ai_count = __builtin_popcountll(ai_board);
            int opp_count = __builtin_popcountll(opp_board);
            if (ai_count > opp_count) eval_score = 10000 + (ai_count - opp_count);
            else if (ai_count < opp_count) eval_score = -10000 + (ai_count - opp_count);
            else eval_score = 0;
        } else {
            eval_score = evaluate(ai_board, opp_board);
        }
        record_tt(hash_key, depth, eval_score, TT_EXACT);
        return eval_score;
    }

    uint64_t moves = board.get_valid_moves_mask(P, O);
    if (moves == 0) {
        if (board.get_valid_moves_mask(O, P) == 0) {
            uint64_t ai_board = is_ai_turn ? P : O;
            uint64_t opp_board = is_ai_turn ? O : P;
            int ai_count = __builtin_popcountll(ai_board);
            int opp_count = __builtin_popcountll(opp_board);
            int eval_score;
            if (ai_count > opp_count) 
                eval_score = 10000 + (ai_count - opp_count) + depth; // Prefers faster wins
            else if (ai_count < opp_count) 
                eval_score = -10000 + (ai_count - opp_count) - depth; // Prefers slower losses
            else 
                eval_score = 0;
            record_tt(hash_key, depth, eval_score, TT_EXACT);
            return eval_score;
        }
        int eval = minimax(board, O, P, depth - 1, alpha, beta, !is_ai_turn);
        if (time_out) return 0;
        record_tt(hash_key, depth, eval, TT_EXACT);
        return eval;
    }

    MoveNode move_list[64];
    int num_moves = 0;
    uint64_t temp_moves = moves;
    while (temp_moves) {
        int pos = __builtin_ctzll(temp_moves);
        move_list[num_moves].pos = pos;
        move_list[num_moves].score = WEIGHTS[pos];
        num_moves++;
        temp_moves &= (temp_moves - 1);
    }

    std::sort(move_list, move_list + num_moves, [](const MoveNode& a, const MoveNode& b) {
        return a.score > b.score;
    });

    int best_eval = is_ai_turn ? -1000000 : 1000000;

    if (is_ai_turn) {
        for (int k = 0; k < num_moves; k++) {
            int i = move_list[k].pos;
            uint64_t next_P = P, next_O = O;
            board.make_move_bitboard(i, next_P, next_O);
            board.empty_cells--;
            
            int eval = minimax(board, next_O, next_P, depth - 1, alpha, beta, false);
            board.empty_cells++;
            
            if (time_out) return 0;

            best_eval = max(best_eval, eval);
            alpha = max(alpha, eval);
            if (beta <= alpha) break;
        }
    } else {
        for (int k = 0; k < num_moves; k++) {
            int i = move_list[k].pos;
            uint64_t next_P = P, next_O = O;
            board.make_move_bitboard(i, next_P, next_O);
            board.empty_cells--;
            
            int eval = minimax(board, next_O, next_P, depth - 1, alpha, beta, true);
            board.empty_cells++;
            
            if (time_out) return 0;

            best_eval = min(best_eval, eval);
            beta = min(beta, eval);
            if (beta <= alpha) break;
        }
    }

    uint8_t flag = TT_EXACT;
    if (best_eval <= orig_alpha) flag = TT_UPPERBOUND;
    else if (best_eval >= orig_beta) flag = TT_LOWERBOUND;

    record_tt(hash_key, depth, best_eval, flag);
    
    return best_eval;
}

int OthelloAI::get_best_move(OthelloBoard& board, int &best_score_out, int &max_depth_out) {
    time_out = false;
    nodes_searched = 0;
    search_end_time = chrono::steady_clock::now() + chrono::milliseconds(max_time_ms);
    max_depth_out = 1; // Default fallback

    int max_target_depth = (board.empty_cells <= end_depth) ? board.empty_cells : mid_depth;
    uint64_t P = (ai_player_color == BLACK) ? board.black_board : board.white_board;
    uint64_t O = (ai_player_color == BLACK) ? board.white_board : board.black_board;
    
    uint64_t moves = board.get_valid_moves_mask(P, O);
    if (moves == 0) return -1;

    MoveNode move_list[64];
    int num_moves = 0;
    uint64_t temp_moves = moves;
    while (temp_moves) {
        int pos = __builtin_ctzll(temp_moves);
        move_list[num_moves].pos = pos;
        move_list[num_moves].score = WEIGHTS[pos];
        num_moves++;
        temp_moves &= (temp_moves - 1);
    }

    int global_best_move = -1;
    int global_best_score = -1000000;

    for (int d = 1; d <= max_target_depth; d++) {
        std::sort(move_list, move_list + num_moves, [](const MoveNode& a, const MoveNode& b) {
            return a.score > b.score;
        });

        int current_depth_best_move = -1;
        int current_depth_best_score = -1000000;
        int alpha = -1000000;
        int beta = 1000000;

        for (int k = 0; k < num_moves; k++) {
            int i = move_list[k].pos;
            uint64_t next_P = P, next_O = O;
            
            board.make_move_bitboard(i, next_P, next_O);
            board.empty_cells--;
            
            int score = minimax(board, next_O, next_P, d - 1, alpha, beta, false);
            
            board.empty_cells++;

            if (time_out) {
                break;
            }

            move_list[k].score = score;

            if (score > current_depth_best_score) {
                current_depth_best_score = score;
                current_depth_best_move = i;
            }
            alpha = max(alpha, current_depth_best_score);
        }

        if (time_out) {
            break;
        }

        global_best_move = current_depth_best_move;
        global_best_score = current_depth_best_score;
        best_score_out = global_best_score;
        max_depth_out = d; // FIX: We successfully completed depth 'd', record it!
        
        if (global_best_score >= 10000) {
            break;
        }
    }

    if (global_best_move == -1 && num_moves > 0) {
        global_best_move = move_list[0].pos;
        best_score_out = move_list[0].score;
    }

    return global_best_move;
}

