# main.py
import pygame
import sys
import os
from constants import WIDTH, HEIGHT
import game_logic as logic
import gui
import time

board = logic.create_initial_board()
selected_piece = None 
turn = 'RED'
game_over = False
winner = None

dragging = False
mouse_pos = (0, 0)
game_state = 'MENU'  # Có 3 trạng thái: 'MENU', 'PLAYING', 'PAUSED'
difficulty = None    
moves_history = []

# Đưa hai biến kiểm soát bộ nhớ AI ra phạm vi toàn cục (Global) để quản lý đồng bộ
last_black_board = None
last_black_move = None

def reset_game():
    global board, turn, selected_piece, game_over, winner, dragging, game_state, difficulty
    global last_black_board, last_black_move, moves_history
    board = logic.create_initial_board()
    turn = 'RED'
    selected_piece = None
    game_over = False
    winner = None
    dragging = False
    game_state = 'MENU' 
    difficulty = None
    last_black_board = None
    last_black_move = None
    pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
    moves_history = []
    print("Game reset thành công!")

def check_game_over_conditions(board, next_turn, logic):
    king_piece = 'K' if next_turn == 'RED' else 'k'
    king_found = False
    for row in board:
        if king_piece in row:
            king_found = True
            break
            
    if not king_found:
        if next_turn == 'RED':
            return True, "BLACK WINS! (Ăn mất Tướng)"
        else:
            return True, "RED WINS! (Ăn mất Tướng)"

    valid_moves = logic.get_all_valid_moves(board, next_turn)
    if not valid_moves:
        if next_turn == 'RED':
            return True, "BLACK WINS!"
        else:
            return True, "RED WINS! "
            
    return False, None

def main():
    global selected_piece, turn, board, game_over, winner, dragging, mouse_pos, game_state, difficulty
    global last_black_board, last_black_move
    
    pygame.init()
    pygame.font.init()
    
    pygame.mixer.init() 
    try:
        move_sound = pygame.mixer.Sound(os.path.join("assets", "move.wav"))
    except (FileNotFoundError, pygame.error):
        move_sound = None

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Cờ Tướng - Hoạt động ổn định")
    clock = pygame.time.Clock()
    
    font = pygame.font.Font('arialbd.ttf', 26)
    large_font = pygame.font.Font('arialbd.ttf', 50)
    gui.load_images()

    running = True
    while running:
        pause_rect = pygame.Rect(0,0,0,0)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if game_state == 'MENU':
                easy_rect, normal_rect, hard_rect = gui.draw_menu_screen(screen, font, large_font)
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if easy_rect.collidepoint(event.pos):
                        difficulty = 'EASY'; game_state = 'PLAYING'
                    elif normal_rect.collidepoint(event.pos):
                        difficulty = 'NORMAL'; game_state = 'PLAYING'
                    elif hard_rect.collidepoint(event.pos):
                        difficulty = 'HARD'; game_state = 'PLAYING'
            
            elif game_state == 'PAUSED':
                resume_rect, menu_rect = gui.draw_pause_screen(screen, large_font, font)
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if resume_rect.collidepoint(event.pos):
                        game_state = 'PLAYING'
                    elif menu_rect.collidepoint(event.pos):
                        reset_game()
            
            elif game_state == 'PLAYING':
                btn_w = 130
                pause_rect = pygame.Rect(WIDTH - btn_w - 25, 25, btn_w, 40)
                
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if pause_rect.collidepoint(event.pos):
                        game_state = 'PAUSED'
                        continue
                        
                    if game_over:
                        play_again_rect = gui.draw_game_over_screen(screen, winner, large_font, font)
                        if play_again_rect.collidepoint(event.pos):
                            reset_game()
                    else:
                        clicked_pos = gui.get_board_coords(event.pos)
                        if clicked_pos:
                            r, c = clicked_pos
                            piece_clicked = board[r][c]
                            if piece_clicked != '.':
                                is_red = piece_clicked.isupper()
                                if (turn == 'RED' and is_red) or (turn == 'BLACK' and not is_red):
                                    selected_piece = (r, c)
                                    dragging = True
                                    mouse_pos = event.pos

                if event.type == pygame.MOUSEMOTION:
                    mouse_pos = event.pos
                    if not game_over and not dragging:
                        if pause_rect.collidepoint(event.pos):
                            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
                            continue
                        hovered_pos = gui.get_board_coords(event.pos)
                        if hovered_pos:
                            hr, hc = hovered_pos
                            p_hover = board[hr][hc]
                            if p_hover != '.':
                                is_red = p_hover.isupper()
                                if (turn == 'RED' and is_red) or (turn == 'BLACK' and not is_red):
                                    pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
                                    continue
                        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)

                if event.type == pygame.MOUSEBUTTONUP:
                    if dragging:
                        dragging = False
                        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
                        r_old, c_old = selected_piece
                        target_pos = gui.get_board_coords(event.pos)
                        
                        if target_pos and target_pos != (r_old, c_old):
                            r, c = target_pos
                            if logic.validate_move(board, r_old, c_old, r, c, turn):
                                if move_sound: move_sound.play()
                                dest_piece = board[r][c]
                                board[r][c] = board[r_old][c_old]
                                board[r_old][c_old] = '.'
                                moves_history.append([[r_old, c_old], [r, c]])

                                is_over, win_text = check_game_over_conditions(board, 'BLACK', logic)
                                if is_over:
                                    winner = win_text
                                    game_over = True
                                    import ai
                                    if last_black_board is not None and last_black_move is not None:
                                        ai.save_bad_move(last_black_board, last_black_move)
                                else:
                                    turn = 'BLACK'
                        selected_piece = None

        if game_state == 'PLAYING' and not game_over and turn == 'BLACK':
            gui.draw_grid(screen)
            gui.draw_pieces(screen, board, dragging, selected_piece, mouse_pos)
            gui.draw_pause_button(screen, font)
            thinking_text = font.render("Máy đang nghĩ...", True, (200, 0, 0))
            screen.blit(thinking_text, (25, 30))
            pygame.display.flip()
            
            import ai
            last_black_board = [row[:] for row in board]
            start_time = time.time()
            ai_move = ai.get_ai_move(board, difficulty, moves_history)
            execution_time = time.time() - start_time
            
            if ai_move:
                print(f"AI suy nghi trong: {execution_time:.4f} giay")                
                last_black_move = [[ai_move[0][0], ai_move[0][1]], [ai_move[1][0], ai_move[1][1]]]
                
                (r1, c1), (r2, c2) = ai_move
                if move_sound: 
                    move_sound.play()
                    
                dest_piece = board[r2][c2]
                board[r2][c2] = board[r1][c1]
                board[r1][c1] = '.'
                moves_history.append([[r1, c1], [r2, c2]])

                is_over, win_text = check_game_over_conditions(board, 'RED', logic)
                if is_over:
                    winner = win_text
                    game_over = True
                else:
                    turn = 'RED'

        # --- PHẦN VẼ ĐỒ HỌA LÊN MÀN HÌNH ---
        if game_state == 'MENU':
            gui.draw_menu_screen(screen, font, large_font)
        elif game_state == 'PLAYING':
            gui.draw_grid(screen)
            gui.draw_pieces(screen, board, dragging, selected_piece, mouse_pos)
            if game_over:
                gui.draw_game_over_screen(screen, winner, large_font, font)
            else:
                turn_text = font.render(f"Lượt: {turn} | Chế độ: {difficulty}", True, (0, 0, 0))
                screen.blit(turn_text, (25, 30))
                gui.draw_pause_button(screen, font)
                    
        elif game_state == 'PAUSED':
            gui.draw_grid(screen)
            gui.draw_pieces(screen, board, dragging, selected_piece, mouse_pos)
            gui.draw_pause_screen(screen, large_font, font)
            
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()