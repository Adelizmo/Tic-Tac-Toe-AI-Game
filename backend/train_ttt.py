import numpy as np
import random
import sys
import os
from sklearn.neural_network import MLPClassifier
import joblib

# =====================================================================
# 1. THE PERFECT MINIMAX ENGINE
# =====================================================================

WINNING_COMBOS = [
    [0, 1, 2], [3, 4, 5], [6, 7, 8], # Rows
    [0, 3, 6], [1, 4, 7], [2, 5, 8], # Columns
    [0, 4, 8], [2, 4, 6]             # Diagonals
]

def check_win(board, player):
    for combo in WINNING_COMBOS:
        if board[combo[0]] == player and board[combo[1]] == player and board[combo[2]] == player:
            return True
    return False

def is_board_full(board):
    return 0 not in board

def minimax(board, depth, is_maximizing):
    if check_win(board, 1): return 10 - depth   # Human (X) win
    if check_win(board, -1): return depth - 10  # AI (O) win
    if is_board_full(board): return 0

    if is_maximizing:
        best_score = -float('inf')
        for i in range(9):
            if board[i] == 0:
                board[i] = 1
                score = minimax(board, depth + 1, False)
                board[i] = 0
                best_score = max(score, best_score)
        return best_score
    else:
        best_score = float('inf')
        for i in range(9):
            if board[i] == 0:
                board[i] = -1
                score = minimax(board, depth + 1, True)
                board[i] = 0
                best_score = min(score, best_score)
        return best_score

def get_best_move(board, player):
    best_move = -1
    if player == 1:
        best_score = -float('inf')
        for i in range(9):
            if board[i] == 0:
                board[i] = 1
                score = minimax(board, 0, False)
                board[i] = 0
                if score > best_score:
                    best_score = score
                    best_move = i
    else:
        best_score = float('inf')
        for i in range(9):
            if board[i] == 0:
                board[i] = -1
                score = minimax(board, 0, True)
                board[i] = 0
                if score < best_score:
                    best_score = score
                    best_move = i
    return best_move


# 2. Data generation engine


def generate_dataset(num_games=3000):
    X_data = []
    y_data = []
    
    seen_boards = set()

    print("--- Phase 1: Simulating Balanced Games ---")
    for game_num in range(1, num_games + 1):
        if game_num % 100 == 0 or game_num == num_games:
            percent = (game_num / num_games) * 100
            sys.stdout.write(f"\rGenerating Data Progress: [{game_num}/{num_games}] ({percent:.1f}%)")
            sys.stdout.flush()

        board = [0] * 9
        
        play_style = "defensive" if random.random() > 0.5 else "offensive"
        
        current_player = 1 if random.random() > 0.5 else -1
        
        while not check_win(board, 1) and not check_win(board, -1) and not is_board_full(board):
            if current_player == -1:
                move = get_best_move(board, -1)
                
                board_key = str(board)
                if board_key not in seen_boards:
                    seen_boards.add(board_key)
                    X_data.append(list(board))
                    y_data.append(move)
            else:
                # Opponent turn
                if play_style == "defensive":
                    move = get_best_move(board, 1)
                else:
                    empty_cells = [i for i, v in enumerate(board) if v == 0]
                    move = random.choice(empty_cells) if empty_cells else -1
            
            if move != -1:
                board[move] = current_player
            current_player = -current_player

    print(f"\nData generation complete! Kept {len(X_data)} UNIQUE operational snapshots.")
    return np.array(X_data), np.array(y_data)


# 3 Training

if __name__ == "__main__":
    DATASET_FILE = "ttt_dataset.pkl"


    if os.path.exists(DATASET_FILE):
        print(f"Found saved dataset file '{DATASET_FILE}'. Loading patterns directly...")
        X, y = joblib.load(DATASET_FILE)
        print(f"Successfully loaded {len(X)} unique training configurations from disk!")
    else:
        print("No saved dataset found. Running simulation engine...")
        X, y = generate_dataset(num_games=4000)
        
        print(f"Saving generated layouts to disk as '{DATASET_FILE}'...")
        joblib.dump((X, y), DATASET_FILE)
        print("Dataset saved successfully!")

    print("\n--- Phase 2: Training Deeper Neural Network ---")
    
    nn_model = MLPClassifier(
        hidden_layer_sizes=(256, 128, 64), 
        max_iter=1500,                      
        alpha=0.001,                        
        random_state=42,
        activation='relu',
        solver='adam',                      
        verbose=True
    )
    
    
    nn_model.fit(X, y)
    print("\n🔥 Model training successfully finished!")
    
    
    joblib.dump(nn_model, "ttt_model.pkl")
    print("Grandmaster brain saved successfully as 'ttt_model.pkl'!")