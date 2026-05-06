#include "OthelloBoard.h"
#include <random>

uint64_t ZOBRIST_BLACK[64];
uint64_t ZOBRIST_WHITE[64];
uint64_t ZOBRIST_BLACK_TURN;

void init_zobrist() {
    std::mt19937_64 rng(123456789);
    for (int i = 0; i < 64; ++i) {
        ZOBRIST_BLACK[i] = rng();
        ZOBRIST_WHITE[i] = rng();
    }
    ZOBRIST_BLACK_TURN = rng();
}

int WEIGHTS[64];
const int RAW_WEIGHTS[36] = {
    100, -20,  20,  20, -20, 100,
    -20, -50,  -5,  -5, -50, -20,
     20,  -5,  15,  15,  -5,  20,
     20,  -5,  15,  15,  -5,  20,
    -20, -50,  -5,  -5, -50, -20,
    100, -20,  20,  20, -20, 100
};

OthelloBoard::OthelloBoard() {
    PLAYABLE_MASK = 0;
    int w_idx = 0;
    for (int r = 1; r <= 6; ++r) {
        for (int c = 1; c <= 6; ++c) {
            PLAYABLE_MASK |= (1ULL << (r * 8 + c));
            WEIGHTS[r * 8 + c] = RAW_WEIGHTS[w_idx++];
        }
    }
    reset_game();
}

uint64_t OthelloBoard::compute_hash() const {
    uint64_t h = 0;
    uint64_t b = black_board;
    while(b) {
        int sq = __builtin_ctzll(b);
        h ^= ZOBRIST_BLACK[sq];
        b &= (b - 1);
    }
    uint64_t w = white_board;
    while(w) {
        int sq = __builtin_ctzll(w);
        h ^= ZOBRIST_WHITE[sq];
        w &= (w - 1);
    }
    if (current_player == BLACK) {
        h ^= ZOBRIST_BLACK_TURN;
    }
    return h;
}

void OthelloBoard::reset_game() {
    black_board = 0;
    white_board = 0;
    white_board |= (1ULL << (3 * 8 + 3));
    black_board |= (1ULL << (3 * 8 + 4));
    black_board |= (1ULL << (4 * 8 + 3));
    white_board |= (1ULL << (4 * 8 + 4));
    empty_cells = 32;
    current_player = BLACK;
    history.clear();
    hash_key = compute_hash();
}

void OthelloBoard::save_state() {
    history.push_back({black_board, white_board, current_player, empty_cells, hash_key});
}

void OthelloBoard::restore_state() {
    if (!history.empty()) {
        GameState st = history.back();
        history.pop_back();
        black_board = st.black_board;
        white_board = st.white_board;
        current_player = st.current_player;
        empty_cells = st.empty_count;
        hash_key = st.hash_key;
    }
}

bool OthelloBoard::make_move_bitboard(int pos, uint64_t& P, uint64_t& O) {
    if ((1ULL << pos) & (P | O)) return false;
    uint64_t flips = 0;
    int dirs[8] = {-9, -8, -7, -1, 1, 7, 8, 9};
    for (int d : dirs) {
        uint64_t dir_flips = 0;
        int curr = pos + d;
        while (curr >= 0 && curr < 64 && ((1ULL << curr) & O)) {
            dir_flips |= (1ULL << curr);
            curr += d;
        }
        if (dir_flips > 0 && curr >= 0 && curr < 64 && ((1ULL << curr) & P)) {
            flips |= dir_flips;
        }
    }
    if (flips == 0) return false;
    P |= flips | (1ULL << pos);
    O &= ~flips;
    return true;
}

uint64_t OthelloBoard::get_valid_moves_mask(uint64_t P, uint64_t O) const {
    uint64_t valid_moves = 0;
    uint64_t empty_cells_mask = ~(P | O) & PLAYABLE_MASK;
    uint64_t e = empty_cells_mask;
    while (e) {
        int i = __builtin_ctzll(e); 
        uint64_t temp_P = P, temp_O = O;
        if (const_cast<OthelloBoard*>(this)->make_move_bitboard(i, temp_P, temp_O)) {
            valid_moves |= (1ULL << i);
        }
        e &= (e - 1); 
    }
    return valid_moves;
}

int OthelloBoard::get_board_at(int pos) const {
    if ((1ULL << pos) & black_board) return BLACK;
    if ((1ULL << pos) & white_board) return WHITE;
    return EMPTY;
}

void OthelloBoard::check_skip_turn() {
    uint64_t P = (current_player == BLACK) ? black_board : white_board;
    uint64_t O = (current_player == BLACK) ? white_board : black_board;
    
    if (get_valid_moves_mask(P, O) == 0 && empty_cells > 0) {
        if (get_valid_moves_mask(O, P) != 0) {
            current_player = 3 - current_player;
        }
    }
}
