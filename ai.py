import json
import os
import random
import game_logic as logic

HISTORY_FILE = "history.json"

def load_bad_moves():
    """Tải danh sách các nước đi tệ từ file JSON"""
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r") as f:
                data = json.load(f)
                return data.get("bad_moves", [])
        except:
            return []
    return []

def check_opening_book(moves_history):
    """Kiểm tra xem các nước đã đi có khớp với sách khai cuộc không"""
    if os.path.exists("book.json"):
        try:
            with open("book.json", "r") as f:
                data = json.load(f)
            
            all_openings = data.get("khai_cuoc", [])
            random.shuffle(all_openings)
            
            for k in all_openings:
                seq = k["sequence"]
                if len(moves_history) < len(seq):
                    match = True
                    for i in range(len(moves_history)):
                        if moves_history[i] != seq[i]:
                            match = False
                            break
                    if match:
                        next_move = seq[len(moves_history)]
                        print(f"-> AI dang danh theo sach khai cuoc: {k['ten']}")
                        return ((next_move[0][0], next_move[0][1]), (next_move[1][0], next_move[1][1]))
        except Exception as e:
            print(f"Loi doc sach khai cuoc: {e}")
            return None
    return None
    
def save_bad_move(board_state, move):
    """Lưu lại thế cờ và nước đi dẫn đến thất bại"""
    bad_moves = load_bad_moves()
    board_string = "".join(["".join(row) for row in board_state])
    record = {"board": board_string, "move": move}
    
    if record not in bad_moves:
        bad_moves.append(record)
        with open(HISTORY_FILE, "w") as f:
            json.dump({"bad_moves": bad_moves}, f, indent=4)

# Bảng điểm lượng giá quân cờ
PIECE_VALUES = {
    'k': 10000, 'r': 900, 'n': 400, 'c': 450, 'b': 200, 'a': 200, 'p': 100,  # Quân Đen (AI)
    'K': -10000, 'R': -900, 'N': -400, 'C': -450, 'B': -200, 'A': -200, 'P': -100 # Quân Đỏ (Người)
}

POSITION_BONUS = {
    'r': [
        [ 0,  0,  5, 10, 10, 10,  5,  0,  0],
        [10, 15, 20, 25, 25, 25, 20, 15, 10],
        [ 5, 10, 15, 20, 20, 20, 15, 10,  5],
        [ 5, 15, 20, 25, 30, 25, 20, 15,  5],
        [ 0, 10, 15, 20, 25, 20, 15, 10,  0],
        [10, 20, 25, 30, 35, 30, 25, 20, 10],
        [15, 25, 30, 35, 40, 35, 30, 25, 15],
        [15, 25, 30, 35, 40, 35, 30, 25, 15],
        [10, 20, 25, 30, 30, 30, 25, 20, 10],
        [ 0,  5, 10, 15,  0, 15, 10,  5,  0]
    ],
    'n': [
        [-10, -5, -5, -5, -5, -5, -5, -5,-10],
        [-5,   0,  5, 10,  5, 10,  5,  0, -5],
        [-5,   5, 10, 15, 20, 15, 10,  5, -5],
        [-5,  10, 15, 20, 25, 20, 15, 10, -5],
        [-5,  10, 15, 25, 30, 25, 15, 10, -5],
        [-5,  15, 20, 30, 35, 30, 20, 15, -5],
        [-5,  15, 25, 30, 30, 30, 25, 15, -5],
        [-5,  10, 20, 25, 25, 25, 20, 10, -5],
        [-5,   5, 10, 15, 15, 15, 10,  5, -5],
        [-10, -5,  0,  5, -5,  5,  0, -5,-10]
    ],
    'c': [
        [ 0,  0,  0,  5,  5,  5,  0,  0,  0],
        [ 5,  5,  5, 10, 15, 10,  5,  5,  5],
        [ 0,  0,  5, 10, 10, 10,  5,  0,  0],
        [ 0, 10, 15, 20, 25, 20, 15, 10,  0],
        [ 0,  5, 10, 15, 20, 15, 10,  5,  0],
        [ 5, 10, 15, 20, 25, 20, 15, 10,  5],
        [ 5, 15, 20, 25, 30, 25, 20, 15,  5],
        [ 0,  5, 10, 10, 15, 10, 10,  5,  0],
        [ 0,  0,  0,  5,  5,  5,  0,  0,  0],
        [ 0,  0,  0,  0,  0,  0,  0,  0,  0]
    ],
    'p': [
        [ 0,  0,  0,  0,  0,  0,  0,  0,  0],
        [ 0,  0,  0,  5,  5,  5,  0,  0,  0],
        [ 0,  0,  0, 10, 10, 10,  0,  0,  0],
        [ 5,  0,  5, 15, 20, 15,  5,  0,  5],
        [ 0,  0,  0,  0,  0,  0,  0,  0,  0],
        [20, 30, 40, 50, 55, 50, 40, 30, 20],
        [30, 45, 50, 65, 70, 65, 50, 45, 30],
        [40, 50, 60, 75, 80, 75, 60, 50, 40],
        [50, 60, 70, 80, 85, 80, 70, 60, 50],
        [10, 15, 20, 30, 30, 30, 20, 15, 10]
    ]
}

def evaluate_board(board):
    """Hàm lượng giá nâng cao - Đồng bộ chuẩn dấu Maximizing/Minimizing"""
    score = 0
    for r in range(10):
        for c in range(9):
            piece = board[r][c]
            if piece != '.':
                piece_lower = piece.lower()
                
                # 1. Tính điểm giá trị quân cờ vật lý cơ bản
                # Sử dụng hàm abs() để lấy giá trị tuyệt đối, sau đó Đen thì (+) còn Đỏ thì (-)
                base_value = abs(PIECE_VALUES.get(piece, 0))
                
                if piece.islower():  # Quân ĐEN (Máy - Maximizing -> Cần điểm Dương)
                    score += base_value
                    # 2. Cộng điểm thưởng vị trí cho quân Đen
                    if piece_lower in POSITION_BONUS:
                        score += POSITION_BONUS[piece_lower][r][c]
                        
                else:  # Quân ĐỎ (Người - Minimizing -> Cần điểm Âm)
                    score -= base_value
                    # 3. Trừ điểm thưởng vị trí cho quân Đỏ (đảo ngược bàn cờ)
                    if piece_lower in POSITION_BONUS:
                        score -= POSITION_BONUS[piece_lower][9 - r][c]
                        
    return score

def alpha_beta(board, depth, alpha, beta, is_maximizing, max_depth=None):
    """Thuật toán Minimax kết hợp cắt tỉa Alpha-Beta chuẩn"""
    if max_depth is None:
        max_depth = depth  # Lưu lại độ sâu ban đầu để tránh in tràn log đệ quy

    if depth == 0:
        return evaluate_board(board), None

    def score_move(m):
        dest_piece = board[m[1][0]][m[1][1]]
        if dest_piece != '.':
            return abs(PIECE_VALUES.get(dest_piece, 0))
        return 0
        
    if is_maximizing:
        max_eval = -float('inf')
        best_move = None
        moves = logic.get_all_valid_moves_fast(board, 'BLACK')
        if not moves:
            return evaluate_board(board), None
            
        # ĐÃ SỬA: Xáo trộn trước, sắp xếp ăn quân sau để bảo toàn Move Ordering tuyệt đối!
        random.shuffle(moves)
        moves.sort(key=score_move, reverse=True)

        # Chỉ in log ở tầng cao nhất (Gốc)
        if depth == max_depth:
            print(f" AI dang quet {len(moves)} huong di o do sau goc depth = {max_depth}...")

        for move in moves:
            (r1, c1), (r2, c2) = move

            if depth == max_depth:
                print(f"   -> Thu nghiem nuoc co: tu [{r1},{c1}] den [{r2},{c2}]")
                
            temp_piece = board[r2][c2]
            board[r2][c2] = board[r1][c1]
            board[r1][c1] = '.'
            
            evaluation, _ = alpha_beta(board, depth - 1, alpha, beta, False, max_depth)
            
            board[r1][c1] = board[r2][c2]
            board[r2][c2] = temp_piece
            
            if evaluation > max_eval:
                max_eval = evaluation
                best_move = move
            alpha = max(alpha, evaluation)
            if beta <= alpha:
                break
        return max_eval, best_move
    else:
        min_eval = float('inf')
        best_move = None
        moves = logic.get_all_valid_moves_fast(board, 'RED')
        if not moves:
            return evaluate_board(board), None
            
        random.shuffle(moves)
        moves.sort(key=score_move, reverse=True)

        for move in moves:
            (r1, c1), (r2, c2) = move
            
            temp_piece = board[r2][c2]
            board[r2][c2] = board[r1][c1]
            board[r1][c1] = '.'
            
            evaluation, _ = alpha_beta(board, depth - 1, alpha, beta, True, max_depth)
            
            board[r1][c1] = board[r2][c2]
            board[r2][c2] = temp_piece
            
            if evaluation < min_eval:
                min_eval = evaluation
                best_move = move
            beta = min(beta, evaluation)
            if beta <= alpha:
                break
        return min_eval, best_move

def get_ai_move(board, difficulty, moves_history):
    moves = logic.get_all_valid_moves(board, 'BLACK')
    if not moves:
        return None
    
    book_move = check_opening_book(moves_history)
    if book_move and book_move in moves:
        return book_move
    
    bad_moves = load_bad_moves()
    board_string = "".join(["".join(row) for row in board])

    filtered_moves = []
    for m in moves:
        m_format = [[m[0][0], m[0][1]], [m[1][0], m[1][1]]]
        is_bad = False
        for bad in bad_moves:
            if bad["board"] == board_string and bad["move"] == m_format:
                is_bad = True
                break
        if not is_bad:
            filtered_moves.append(m)

    # Nếu tất cả các nước đều là nước tệ, dùng lại danh sách gốc để tránh lỗi không có nước đi
    if not filtered_moves:
        filtered_moves = moves
        
    # ĐÃ SỬA: Đưa bài toán cấu hình độ sâu chuẩn xác, không bị phụ thuộc bộ lọc nước đi tệ
    if difficulty == 'EASY':
        _, best_move = alpha_beta(board, 2, -float('inf'), float('inf'), True)
    elif difficulty == 'NORMAL':
        _, best_move = alpha_beta(board, 3, -float('inf'), float('inf'), True)
    elif difficulty == 'HARD':
        _, best_move = alpha_beta(board, 4, -float('inf'), float('inf'), True)

    # ĐÓNG GÓI CHUẨN: Nếu nước tối ưu bị chặn bởi danh sách nước đi tệ, máy sẽ ưu tiên lấy nước tốt kế tiếp có sẵn trong filtered_moves
    if best_move in filtered_moves:
        return best_move
    return random.choice(filtered_moves)