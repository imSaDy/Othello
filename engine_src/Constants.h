#ifndef CONSTANTS_H
#define CONSTANTS_H

#include <cstdint>

const int EMPTY = 0;
const int BLACK = 1;
const int WHITE = 2;

extern int WEIGHTS[64];
extern const int RAW_WEIGHTS[36];

struct GameState {
    uint64_t black_board;
    uint64_t white_board;
    int current_player;
    int empty_count;
    uint64_t hash_key;
};

#endif
