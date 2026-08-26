# game_logic.py
from constants import ROWS, COLS

def create_initial_board():
    return [
        ['r', 'n', 'b', 'a', 'k', 'a', 'b', 'n', 'r'],
        ['.', '.', '.', '.', '.', '.', '.', '.', '.'],
        ['.', 'c', '.', '.', '.', '.', '.', 'c', '.'],
        ['p', '.', 'p', '.', 'p', '.', 'p', '.', 'p'],
        ['.', '.', '.', '.', '.', '.', '.', '.', '.'],
        ['.', '.', '.', '.', '.', '.', '.', '.', '.'],
        ['P', '.', 'P', '.', 'P', '.', 'P', '.', 'P'],
        ['.', 'C', '.', '.', '.', '.', '.', 'C', '.'],
        ['.', '.', '.', '.', '.', '.', '.', '.', '.'],
        ['R', 'N', 'B', 'A', 'K', 'A', 'B', 'N', 'R']
    ]

def is_same_side(p1, p2):
    if p1 == '.' or p2 == '.': return False
    return p1.isupper() == p2.isupper()

def count_obstacles(board, r1, c1, r2, c2):
    count = 0
    if r1 == r2:
        step = 1 if c2 > c1 else -1
        for c in range(c1 + step, c2, step):
            if board[r1][c] != '.': count += 1
    elif c1 == c2:
        step = 1 if r2 > r1 else -1
        for r in range(r1 + step, r2, step):
            if board[r][c1] != '.': count += 1
    return count

def is_in_palace(r, c, color):
    if c < 3 or c > 5: return False
    if color == 'RED': return 7 <= r <= 9
    else: return 0 <= r <= 2

def validate_xe(board, r1, c1, r2, c2):
    if r1 != r2 and c1 != c2: return False
    if count_obstacles(board, r1, c1, r2, c2) > 0: return False
    return True

def validate_phao(board, r1, c1, r2, c2):
    if r1 != r2 and c1 != c2: return False
    obstacles = count_obstacles(board, r1, c1, r2, c2)
    dest = board[r2][c2]
    if dest == '.': return obstacles == 0
    else: return obstacles == 1

def validate_ma(board, r1, c1, r2, c2):
    dr, dc = r1 - r2, c1 - c2
    if not ((abs(dr) == 2 and abs(dc) == 1) or (abs(dr) == 1 and abs(dc) == 2)): return False
    if abs(dr) == 2:
        if board[(r1 + r2) // 2][c1] != '.': return False
    else:
        if board[r1][(c1 + c2) // 2] != '.': return False
    return True

def validate_tuong_voi(board, r1, c1, r2, c2, color):
    if abs(r1 - r2) != 2 or abs(c1 - c2) != 2: return False
    if board[(r1 + r2) // 2][(c1 + c2) // 2] != '.': return False
    if color == 'RED' and r2 < 5: return False
    if color == 'BLACK' and r2 > 4: return False
    return True

def validate_si(board, r1, c1, r2, c2, color):
    if abs(r1 - r2) != 1 or abs(c1 - c2) != 1: return False
    return is_in_palace(r2, c2, color)

def validate_tuong_soai(board, r1, c1, r2, c2, color):
    if abs(r1 - r2) + abs(c1 - c2) != 1: return False
    return is_in_palace(r2, c2, color)

def validate_tot(board, r1, c1, r2, c2, color):
    dr, dc = r2 - r1, c2 - c1
    if color == 'RED':
        if dr == -1 and dc == 0: return True
        if r1 <= 4 and dr == 0 and abs(dc) == 1: return True
    else:
        if dr == 1 and dc == 0: return True
        if r1 >= 5 and dr == 0 and abs(dc) == 1: return True
    return False

def is_kings_facing(board):
    r_k, c_k, r_K, c_K = None, None, None, None
    for r in range(ROWS):
        for c in range(COLS):
            if board[r][c] == 'k': r_k, c_k = r, c
            elif board[r][c] == 'K': r_K, c_K = r, c
            
    if r_k is None or r_K is None: return False
    if c_k != c_K: return False
    obstacles = 0
    for r in range(r_k + 1, r_K):
        if board[r][c_k] != '.': obstacles += 1
    return obstacles == 0

def is_king_in_check(board, side):
    """
    Kiểm tra xem quân Tướng của phe 'side' có đang bị đối phương chiếu hay không.
    """
    # 1. Định vị tọa độ quân Tướng của phe mình trên bàn cờ
    king_piece = 'K' if side == 'RED' else 'k'
    king_pos = None
    for r in range(ROWS):
        for c in range(COLS):
            if board[r][c] == king_piece:
                king_pos = (r, c)
                break
        if king_pos: break
        
    # Bảo hiểm nếu không tìm thấy Tướng (tránh lỗi crash game)
    if not king_pos: return False 
    kr, kc = king_pos
    
    # 2. Quét toàn bộ bàn cờ để xem có quân nào của đối phương có thể ăn được Tướng không
    enemy_side = 'BLACK' if side == 'RED' else 'RED'
    for r in range(ROWS):
        for c in range(COLS):
            piece = board[r][c]
            if piece != '.':
                # Kiểm tra xem quân cờ đó có phải thuộc phe đối phương không
                is_enemy = (enemy_side == 'RED' and piece.isupper()) or (enemy_side == 'BLACK' and not piece.isupper())
                if is_enemy:
                    # Kiểm tra khả năng di chuyển vật lý thuần túy (không gọi đệ quy validate_move)
                    p_type = piece.lower()
                    valid = False
                    if p_type == 'r': valid = validate_xe(board, r, c, kr, kc)
                    elif p_type == 'n': valid = validate_ma(board, r, c, kr, kc)
                    elif p_type == 'c': valid = validate_phao(board, r, c, kr, kc)
                    elif p_type == 'b': valid = validate_tuong_voi(board, r, c, kr, kc, enemy_side)
                    elif p_type == 'a': valid = validate_si(board, r, c, kr, kc, enemy_side)
                    elif p_type == 'k': valid = validate_tuong_soai(board, r, c, kr, kc, enemy_side)
                    elif p_type == 'p': valid = validate_tot(board, r, c, kr, kc, enemy_side)
                    
                    if valid: 
                        return True # Có ít nhất một quân địch đang dọa ăn Tướng
    return False

def validate_move(board, r1, c1, r2, c2, side):
    piece = board[r1][c1]
    p_type = piece.lower()
    if is_same_side(board[r1][c1], board[r2][c2]): return False
    valid = False
    if p_type == 'r': valid = validate_xe(board, r1, c1, r2, c2)
    elif p_type == 'n': valid = validate_ma(board, r1, c1, r2, c2)
    elif p_type == 'c': valid = validate_phao(board, r1, c1, r2, c2)
    elif p_type == 'b': valid = validate_tuong_voi(board, r1, c1, r2, c2, side)
    elif p_type == 'a': valid = validate_si(board, r1, c1, r2, c2, side)
    elif p_type == 'k': valid = validate_tuong_soai(board, r1, c1, r2, c2, side)
    elif p_type == 'p': valid = validate_tot(board, r1, c1, r2, c2, side)
    
    if not valid: return False
    
    # --- BẮT ĐẦU GIẢ LẬP NƯỚC ĐI ---
    temp_dest = board[r2][c2]
    board[r2][c2] = board[r1][c1]
    board[r1][c1] = '.'
    
    # 🔴 ĐIỀU KIỆN LUẬT MỚI: 
    # Nước đi KHÔNG được làm lộ mặt Tướng (is_kings_facing) VÀ KHÔNG được để Tướng bị chiếu (is_king_in_check)
    illegal = is_kings_facing(board) or is_king_in_check(board, side)
    
    # --- HOÀN TRẢ LẠI BÀN CỜ SAU KHI THỬ ---
    board[r1][c1] = board[r2][c2]
    board[r2][c2] = temp_dest
    
    return not illegal # Nếu nước đi phạm luật (illegal=True) thì trả về False (Không hợp lệ)

def get_all_valid_moves(board, side):
    valid_moves = []
    for r in range(ROWS):
        for c in range(COLS):
            piece = board[r][c]
            if piece != '.':
                is_red = piece.isupper()
                if (side == 'RED' and is_red) or (side == 'BLACK' and not is_red):
                    for tr in range(ROWS):
                        for tc in range(COLS):
                            if validate_move(board, r, c, tr, tc, side):
                                valid_moves.append(((r, c), (tr, tc)))
    return valid_moves

def validate_move_fast(board, r1, c1, r2, c2, side):
    """
    Hàm kiểm tra nước đi siêu tốc dành riêng cho AI giả lập.
    Bỏ qua các bước kiểm tra rườm rà, chỉ tập trung xem nước đi có hợp lệ 
    về mặt hình học và có làm mất Tướng hay không.
    """
    piece = board[r1][c1]
    p_type = piece.lower()
    if is_same_side(board[r1][c1], board[r2][c2]): return False
    
    # Kiểm tra di chuyển vật lý
    valid = False
    if p_type == 'r': valid = validate_xe(board, r1, c1, r2, c2)
    elif p_type == 'n': valid = validate_ma(board, r1, c1, r2, c2)
    elif p_type == 'c': valid = validate_phao(board, r1, c1, r2, c2)
    elif p_type == 'b': valid = validate_tuong_voi(board, r1, c1, r2, c2, side)
    elif p_type == 'a': valid = validate_si(board, r1, c1, r2, c2, side)
    elif p_type == 'k': valid = validate_tuong_soai(board, r1, c1, r2, c2, side)
    elif p_type == 'p': valid = validate_tot(board, r1, c1, r2, c2, side)
    
    if not valid: return False
    
    # Giả lập nhanh
    temp_dest = board[r2][c2]
    board[r2][c2] = board[r1][c1]
    board[r1][c1] = '.'
    
    # Kiểm tra xem nước đi này có trực tiếp làm lộ mặt tướng hoặc bị chiếu không
    illegal = is_kings_facing(board) or is_king_in_check(board, side)
    
    board[r1][c1] = board[r2][c2]
    board[r2][c2] = temp_dest
    
    return not illegal

def get_all_valid_moves_fast(board, side):
    """Hàm tạo nước đi siêu tốc cho AI"""
    valid_moves = []
    for r in range(ROWS):
        for c in range(COLS):
            piece = board[r][c]
            if piece != '.':
                is_red = piece.isupper()
                if (side == 'RED' and is_red) or (side == 'BLACK' and not is_red):
                    for tr in range(ROWS):
                        for tc in range(COLS):
                            if validate_move_fast(board, r, c, tr, tc, side):
                                valid_moves.append(((r, c), (tr, tc)))
    return valid_moves