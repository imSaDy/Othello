#include <iostream>
#include <vector>
#include <algorithm>
#include <cstring>
#include <string>

using namespace std;

const int EMPTY = 0;
const int BLACK = 1;
const int WHITE = 2;

// وزن‌های استاتیک دقیقاً متناظر با اندیس‌های تخته
int WEIGHTS[64];
const int RAW_WEIGHTS[36] = {
    100, -20,  20,  20, -20, 100,
    -20, -50,  -5,  -5, -50, -20,
     20,  -5,  15,  15,  -5,  20,
     20,  -5,  15,  15,  -5,  20,
    -20, -50,  -5,  -5, -50, -20,
    100, -20,  20,  20, -20, 100
};

struct GameState {
    uint64_t black_board;
    uint64_t white_board;
    int current_player;
    int empty_count;
};

class FastOthello {
public:
    uint64_t black_board;
    uint64_t white_board;
    uint64_t PLAYABLE_MASK;

    int current_player;
    int empty_cells;
    
    std::vector<GameState> history;
    int ai_player_color;
    int mid_depth;
    int end_depth;

    FastOthello(int ai_color = WHITE, int mid_d = 10, int end_d = 18) {
        // ایجاد ماسک برای خانه‌های مجاز 6x6
        PLAYABLE_MASK = 0;
        int w_idx = 0;
        for (int r = 1; r <= 6; ++r) {
            for (int c = 1; c <= 6; ++c) {
                PLAYABLE_MASK |= (1ULL << (r * 8 + c));
                WEIGHTS[r * 8 + c] = RAW_WEIGHTS[w_idx++];
            }
        }
        reset_game(ai_color, mid_d, end_d);
    }

    void reset_game(int ai_color, int mid_d, int end_d) {
        ai_player_color = ai_color;
        mid_depth = mid_d;
        end_depth = end_d;

        black_board = 0;
        white_board = 0;
        
        // چیدمان اولیه مهره‌ها
        white_board |= (1ULL << (3 * 8 + 3));
        black_board |= (1ULL << (3 * 8 + 4));
        black_board |= (1ULL << (4 * 8 + 3));
        white_board |= (1ULL << (4 * 8 + 4));

        empty_cells = 32;
        current_player = BLACK;
        history.clear();
    }

    void save_state() {
        history.push_back({black_board, white_board, current_player, empty_cells});
    }

    void restore_state() {
        if (!history.empty()) {
            GameState st = history.back();
            history.pop_back();
            black_board = st.black_board;
            white_board = st.white_board;
            current_player = st.current_player;
            empty_cells = st.empty_count;
        }
    }

    // تابع جادویی بیت‌بورد: بدون حلقه کُند و بدون memcpy
    bool make_move_bitboard(int pos, uint64_t& P, uint64_t& O) {
        if ((1ULL << pos) & (P | O)) return false; // اگر خانه پر است
        
        uint64_t flips = 0;
        int dirs[8] = {-9, -8, -7, -1, 1, 7, 8, 9};
        
        for (int d : dirs) {
            uint64_t dir_flips = 0;
            int curr = pos + d;
            
            // تا زمانی که به مهره حریف می‌خوریم جلو می‌رویم
            while (curr >= 0 && curr < 64 && ((1ULL << curr) & O)) {
                dir_flips |= (1ULL << curr);
                curr += d;
            }
            // اگر در انتها به مهره خودی رسیدیم، مهره‌ها برمی‌گردند
            if (dir_flips > 0 && curr >= 0 && curr < 64 && ((1ULL << curr) & P)) {
                flips |= dir_flips;
            }
        }
        
        if (flips == 0) return false;
        
        // اعمال حرکت با عملیات منطقی (بسیار سریع)
        P |= flips | (1ULL << pos);
        O &= ~flips;
        return true;
    }

    uint64_t get_valid_moves_mask(uint64_t P, uint64_t O) {
        uint64_t valid_moves = 0;
        for (int i = 0; i < 64; ++i) {
            if (((1ULL << i) & PLAYABLE_MASK) && !((1ULL << i) & (P | O))) {
                uint64_t temp_P = P, temp_O = O;
                if (make_move_bitboard(i, temp_P, temp_O)) {
                    valid_moves |= (1ULL << i);
                }
            }
        }
        return valid_moves;
    }

    int evaluate(uint64_t ai_board, uint64_t opp_board) {
        int score = 0;
        for (int i = 0; i < 64; ++i) {
            if ((1ULL << i) & ai_board) score += WEIGHTS[i];
            else if ((1ULL << i) & opp_board) score -= WEIGHTS[i];
        }
        return score;
    }

    int minimax(uint64_t P, uint64_t O, int depth, int alpha, int beta, bool is_ai_turn, int ai_player) {
        if (depth == 0 || empty_cells == 0) {
            return evaluate((ai_player == current_player == is_ai_turn) ? P : O, 
                            (ai_player == current_player == is_ai_turn) ? O : P);
        }

        uint64_t moves = get_valid_moves_mask(P, O);
        if (moves == 0) {
            if (get_valid_moves_mask(O, P) == 0) { // پایان بازی
                return evaluate((ai_player == current_player == is_ai_turn) ? P : O, 
                                (ai_player == current_player == is_ai_turn) ? O : P);
            }
            // رد شدن نوبت
            return minimax(O, P, depth - 1, alpha, beta, !is_ai_turn, ai_player);
        }

        if (is_ai_turn) {
            int max_eval = -1000000;
            for (int i = 0; i < 64; ++i) {
                if ((1ULL << i) & moves) {
                    uint64_t next_P = P, next_O = O;
                    make_move_bitboard(i, next_P, next_O);
                    empty_cells--;
                    int eval = minimax(next_O, next_P, depth - 1, alpha, beta, false, ai_player);
                    empty_cells++;
                    max_eval = max(max_eval, eval);
                    alpha = max(alpha, eval);
                    if (beta <= alpha) break;
                }
            }
            return max_eval;
        } else {
            int min_eval = 1000000;
            for (int i = 0; i < 64; ++i) {
                if ((1ULL << i) & moves) {
                    uint64_t next_P = P, next_O = O;
                    make_move_bitboard(i, next_P, next_O);
                    empty_cells--;
                    int eval = minimax(next_O, next_P, depth - 1, alpha, beta, true, ai_player);
                    empty_cells++;
                    min_eval = min(min_eval, eval);
                    beta = min(beta, eval);
                    if (beta <= alpha) break;
                }
            }
            return min_eval;
        }
    }

    int get_best_move(int ai_player, int &best_score_out) {
        int depth = (empty_cells <= end_depth) ? empty_cells : mid_depth;
        uint64_t P = (ai_player == BLACK) ? black_board : white_board;
        uint64_t O = (ai_player == BLACK) ? white_board : black_board;
        
        uint64_t moves = get_valid_moves_mask(P, O);
        if (moves == 0) return -1;

        int best_move = -1;
        int best_score = -1000000;
        
        save_state();

        for (int i = 0; i < 64; ++i) {
            if ((1ULL << i) & moves) {
                uint64_t next_P = P, next_O = O;
                make_move_bitboard(i, next_P, next_O);
                empty_cells--;
                int score = minimax(next_O, next_P, depth - 1, -1000000, 1000000, false, ai_player);
                empty_cells++;

                if (score > best_score) {
                    best_score = score;
                    best_move = i;
                }
            }
        }
        best_score_out = best_score;
        return best_move;
    }
    
    // تابع واسط برای هماهنگی با توابع قبلی پایتون (تولید آرایه کلاسیک برای نمایش در GUI)
    int get_board_at(int pos) {
        if ((1ULL << pos) & black_board) return BLACK;
        if ((1ULL << pos) & white_board) return WHITE;
        return EMPTY;
    }
};

// این کدها را به انتهای فایل خود اضافه کنید

void check_skip_turn(FastOthello &game) {
    uint64_t P = (game.current_player == BLACK) ? game.black_board : game.white_board;
    uint64_t O = (game.current_player == BLACK) ? game.white_board : game.black_board;
    
    if (game.get_valid_moves_mask(P, O) == 0 && game.empty_cells > 0) {
        uint64_t opp_P = O;
        uint64_t opp_O = P;
        // بررسی اینکه آیا حریف حرکتی دارد یا نه
        if (game.get_valid_moves_mask(opp_P, opp_O) != 0) {
            game.current_player = 3 - game.current_player; // پرش نوبت
        }
    }
}

int main() {
    int ai_color = WHITE;
    int mid_depth = 10;
    int end_depth = 18;
    string cmd;

    FastOthello game(ai_color, mid_depth, end_depth);

    while (cin >> cmd) {
        if (cmd == "INIT") {
            cin >> ai_color >> mid_depth >> end_depth;
            game.reset_game(ai_color, mid_depth, end_depth);
            cout << "OK\n"; cout.flush();
        }
        else if (cmd == "CLICK" || cmd == "APPLY_AI_MOVE") {
            int pos; cin >> pos;
            if (cmd == "CLICK") game.save_state();
            
            uint64_t &P = (game.current_player == BLACK) ? game.black_board : game.white_board;
            uint64_t &O = (game.current_player == BLACK) ? game.white_board : game.black_board;
            
            if (game.make_move_bitboard(pos, P, O)) {
                game.empty_cells--;
                game.current_player = 3 - game.current_player;
                check_skip_turn(game);
                cout << "OK\n";
            } else {
                if (cmd == "CLICK") game.history.pop_back();
                cout << "INVALID\n";
            }
            cout.flush();
        }
        else if (cmd == "AI_PLAY") {
            int best_score = 0;
            int best_move = game.get_best_move(game.ai_player_color, best_score); 
            
            if (best_move != -1) {
                cout << "AI_MOVE " << best_move << " " << best_score << "\n";
            } else {
                cout << "AI_NOMOVES\n";
            }
            cout.flush();
        }
        else if (cmd == "SHOW") {
            int x = 0, o = 0;
            // شمارش مهره‌ها
            for (int i = 0; i < 64; i++) {
                if ((1ULL << i) & game.black_board) x++;
                else if ((1ULL << i) & game.white_board) o++;
            }
            cout << "DATA " << game.current_player << " " << x << " " << o << " " << game.empty_cells << " ";
            
            // ارسال وضعیت صفحه
            for (int r = 1; r <= 6; r++) {
                for (int c = 1; c <= 6; c++) {
                    int p = r * 8 + c;
                    int piece = EMPTY;
                    if ((1ULL << p) & game.black_board) piece = BLACK;
                    else if ((1ULL << p) & game.white_board) piece = WHITE;
                    else if (!((1ULL << p) & game.PLAYABLE_MASK)) piece = 3; // WALL
                    
                    cout << piece << (c == 6 && r == 6 ? "" : ",");
                }
            }
            
            // محاسبه حرکات مجاز
            uint64_t P = (game.current_player == BLACK) ? game.black_board : game.white_board;
            uint64_t O = (game.current_player == BLACK) ? game.white_board : game.black_board;
            uint64_t moves = game.get_valid_moves_mask(P, O);
            
            cout << " ";
            if (moves == 0) cout << "NONE";
            else {
                bool first = true;
                for (int i = 0; i < 64; i++) {
                    if ((1ULL << i) & moves) {
                        if (!first) cout << ",";
                        cout << i;
                        first = false;
                    }
                }
            }
            cout << "\n"; cout.flush();
        }
        else if (cmd == "UNDO") {
            game.restore_state();
            cout << "OK\n"; cout.flush();
        }
        else if (cmd == "NEW_GAME") {
            game.reset_game(game.ai_player_color, game.mid_depth, game.end_depth);
            cout << "OK\n"; cout.flush();
        }
    }
    return 0;
}
