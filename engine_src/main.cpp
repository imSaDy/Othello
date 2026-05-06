#include <iostream>
#include <string>
#include "OthelloBoard.h"
#include "OthelloAI.h"

using namespace std;

// FIX: Explicitly declare this function so the compiler does not fail!
extern void init_zobrist();

int main() {
    init_zobrist(); 
    
    OthelloBoard board;
    OthelloAI ai(WHITE, 10, 18);
    string cmd;

    while (cin >> cmd) {
        if (cmd == "INIT") {
            int ai_color, mid_depth, end_depth;
            cin >> ai_color >> mid_depth >> end_depth;
            ai.ai_player_color = ai_color;
            ai.mid_depth = mid_depth;
            ai.end_depth = end_depth;
            board.reset_game();
            cout << "OK\n"; cout.flush();
        }
        else if (cmd == "CLICK" || cmd == "APPLY_AI_MOVE") {
            int pos; cin >> pos;
            
            board.save_state(); 
            
            uint64_t &P = (board.current_player == BLACK) ? board.black_board : board.white_board;
            uint64_t &O = (board.current_player == BLACK) ? board.white_board : board.black_board;
            
            if (board.make_move_bitboard(pos, P, O)) {
                board.empty_cells--;
                board.current_player = 3 - board.current_player;
                board.check_skip_turn();
                board.hash_key = board.compute_hash(); 
                cout << "OK\n";
            } else {
                board.history.pop_back(); 
                cout << "INVALID\n";
            }
            cout.flush();
        }
        else if (cmd == "AI_PLAY") {
            int current_player, m_depth, e_depth, max_time;
            cin >> current_player >> m_depth >> e_depth >> max_time; 
            
            ai.ai_player_color = current_player; 
            ai.mid_depth = m_depth;
            ai.end_depth = e_depth;
            ai.max_time_ms = max_time; 

            int best_score = 0;
            int max_depth_reached = 0; // NEW: Variable to hold the depth
            
            // Pass it to the function
            int best_move = ai.get_best_move(board, best_score, max_depth_reached); 
            
            if (best_move != -1) {
                // NEW: Print the depth to Python!
                cout << "AI_MOVE " << best_move << " " << best_score << " " << max_depth_reached << "\n";
            } else {
                cout << "AI_NOMOVES\n";
            }
            cout.flush();
        }
        else if (cmd == "SHOW") {
            int x = 0, o = 0;
            for (int i = 0; i < 64; i++) {
                if ((1ULL << i) & board.black_board) x++;
                else if ((1ULL << i) & board.white_board) o++;
            }
            cout << "DATA " << board.current_player << " " << x << " " << o << " " << board.empty_cells << " ";
            
            for (int r = 1; r <= 6; r++) {
                for (int c = 1; c <= 6; c++) {
                    int p = r * 8 + c;
                    int piece = 0; // EMPTY
                    if ((1ULL << p) & board.black_board) piece = 1; // BLACK
                    else if ((1ULL << p) & board.white_board) piece = 2; // WHITE
                    else if (!((1ULL << p) & board.PLAYABLE_MASK)) piece = 3; 
                    
                    cout << piece << (c == 6 && r == 6 ? "" : ",");
                }
            }
            
            uint64_t P = (board.current_player == BLACK) ? board.black_board : board.white_board;
            uint64_t O = (board.current_player == BLACK) ? board.white_board : board.black_board;
            uint64_t moves = board.get_valid_moves_mask(P, O);
            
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
            board.restore_state();
            cout << "OK\n"; cout.flush();
        }
        else if (cmd == "NEW_GAME") {
            board.reset_game();
            cout << "OK\n"; cout.flush();
        }
    }
    return 0;
}