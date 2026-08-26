# gui.py
import pygame
import os
import sys
from constants import (CELL_SIZE, ROWS, COLS, WIDTH, HEIGHT, MARGIN_X, MARGIN_Y,
                       WOOD_COLOR, LINE_COLOR, RED_COLOR, BLACK_COLOR, 
                       BUTTON_COLOR, BUTTON_HOVER_COLOR, OVERLAY_COLOR)

PIECE_IMAGES = {}

def load_images():
    pieces = ['r', 'n', 'b', 'a', 'k', 'c', 'p', 'R', 'N', 'B', 'A', 'K', 'C', 'P']
    piece_size = CELL_SIZE - 4
    for p in pieces:
        filename = f"{p}_red.png" if p.isupper() else f"{p}_black.png"
        path = os.path.join("assets", filename)
        try:
            image = pygame.image.load(path).convert_alpha()
            image = pygame.transform.smoothscale(image, (piece_size, piece_size))
            PIECE_IMAGES[p] = image
        except FileNotFoundError:
            print(f"LỖI: Không tìm thấy file ảnh '{filename}' trong thư mục assets.")
            sys.exit()

def get_board_coords(mouse_pos):
    x, y = mouse_pos
    c = round((x - MARGIN_X) / CELL_SIZE)
    r = round((y - MARGIN_Y) / CELL_SIZE)
    if 0 <= r < ROWS and 0 <= c < COLS: return r, c
    return None

def draw_menu_screen(screen, font, large_font):
    screen.fill(WOOD_COLOR)
    title_surf = large_font.render("CỜ TƯỚNG", True, RED_COLOR)
    title_rect = title_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 140))
    screen.blit(title_surf, title_rect)
    
    sub_surf = font.render("Chọn Mức Độ Chơi", True, BLACK_COLOR)
    sub_rect = sub_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 80))
    screen.blit(sub_surf, sub_rect)
    
    btn_w, btn_h = 240, 55
    start_y = HEIGHT // 2 - 20
    gap = 75
    m_pos = pygame.mouse.get_pos()
    
    easy_rect = pygame.Rect((WIDTH - btn_w) // 2, start_y, btn_w, btn_h)
    normal_rect = pygame.Rect((WIDTH - btn_w) // 2, start_y + gap, btn_w, btn_h)
    hard_rect = pygame.Rect((WIDTH - btn_w) // 2, start_y + gap * 2, btn_w, btn_h)
    
    for rect, text in [(easy_rect, "Dễ"), (normal_rect, "Bình thường"), (hard_rect, "Khó")]:
        color = BUTTON_HOVER_COLOR if rect.collidepoint(m_pos) else BUTTON_COLOR
        pygame.draw.rect(screen, color, rect, border_radius=12)
        pygame.draw.rect(screen, LINE_COLOR, rect, 2, border_radius=12)
        txt_surf = font.render(text, True, (255, 255, 255))
        screen.blit(txt_surf, txt_surf.get_rect(center=rect.center))

    if easy_rect.collidepoint(m_pos) or normal_rect.collidepoint(m_pos) or hard_rect.collidepoint(m_pos):
        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
    else:
        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
        
    return easy_rect, normal_rect, hard_rect

def draw_grid(screen):
    screen.fill(WOOD_COLOR)
    for r in range(ROWS):
        start = (MARGIN_X, MARGIN_Y + r * CELL_SIZE)
        end = (MARGIN_X + (COLS - 1) * CELL_SIZE, MARGIN_Y + r * CELL_SIZE)
        pygame.draw.line(screen, LINE_COLOR, start, end, 2)
    for c in range(COLS):
        top_s = (MARGIN_X + c * CELL_SIZE, MARGIN_Y)
        top_e = (MARGIN_X + c * CELL_SIZE, MARGIN_Y + 4 * CELL_SIZE)
        bot_s = (MARGIN_X + c * CELL_SIZE, MARGIN_Y + 5 * CELL_SIZE)
        bot_e = (MARGIN_X + c * CELL_SIZE, MARGIN_Y + 9 * CELL_SIZE)
        pygame.draw.line(screen, LINE_COLOR, top_s, top_e, 2)
        pygame.draw.line(screen, LINE_COLOR, bot_s, bot_e, 2)
        
    # Cập nhật đường biên sông bên phải theo tọa độ động
    right_edge = MARGIN_X + (COLS - 1) * CELL_SIZE
    pygame.draw.line(screen, LINE_COLOR, (MARGIN_X, MARGIN_Y + 4*CELL_SIZE), (MARGIN_X, MARGIN_Y + 5*CELL_SIZE), 2)
    pygame.draw.line(screen, LINE_COLOR, (right_edge, MARGIN_Y + 4*CELL_SIZE), (right_edge, MARGIN_Y + 5*CELL_SIZE), 2)
    
    # Cung điện
    pygame.draw.line(screen, LINE_COLOR, (MARGIN_X + 3*CELL_SIZE, MARGIN_Y), (MARGIN_X + 5*CELL_SIZE, MARGIN_Y + 2*CELL_SIZE), 2)
    pygame.draw.line(screen, LINE_COLOR, (MARGIN_X + 5*CELL_SIZE, MARGIN_Y), (MARGIN_X + 3*CELL_SIZE, MARGIN_Y + 2*CELL_SIZE), 2)
    pygame.draw.line(screen, LINE_COLOR, (MARGIN_X + 3*CELL_SIZE, MARGIN_Y + 7*CELL_SIZE), (MARGIN_X + 5*CELL_SIZE, MARGIN_Y + 9*CELL_SIZE), 2)
    pygame.draw.line(screen, LINE_COLOR, (MARGIN_X + 5*CELL_SIZE, MARGIN_Y + 7*CELL_SIZE), (MARGIN_X + 3*CELL_SIZE, MARGIN_Y + 9*CELL_SIZE), 2)

def draw_pieces(screen, board, dragging, selected_piece, mouse_pos):
    piece_size = CELL_SIZE - 4
    offset = piece_size // 2
    for r in range(ROWS):
        for c in range(COLS):
            piece = board[r][c]
            if piece == '.' or (dragging and selected_piece == (r, c)): continue
            center_x, center_y = MARGIN_X + c * CELL_SIZE, MARGIN_Y + r * CELL_SIZE
            image = PIECE_IMAGES.get(piece)
            if image: screen.blit(image, (center_x - offset, center_y - offset))

    if dragging and selected_piece:
        r, c = selected_piece
        image = PIECE_IMAGES.get(board[r][c])
        if image:
            mx, my = mouse_pos
            lifted_size = int(piece_size * 1.15)
            lifted_image = pygame.transform.smoothscale(image, (lifted_size, lifted_size))
            lifted_offset = lifted_size // 2
            shadow = pygame.Surface((lifted_size, lifted_size), pygame.SRCALPHA)
            pygame.draw.circle(shadow, (0, 0, 0, 70), (lifted_offset, lifted_offset), lifted_offset)
            screen.blit(shadow, (mx - lifted_offset + 7, my - lifted_offset + 7))
            screen.blit(lifted_image, (mx - lifted_offset, my - lifted_offset))

def draw_game_over_screen(screen, winner_text, large_font, font):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill(OVERLAY_COLOR)
    screen.blit(overlay, (0, 0))
    win_color = RED_COLOR if "RED" in winner_text else BLACK_COLOR
    text_surf = large_font.render(winner_text, True, win_color)
    text_rect = text_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 50))
    pygame.draw.rect(screen, (255, 255, 255), text_rect.inflate(20, 20))
    pygame.draw.rect(screen, (0, 0, 0), text_rect.inflate(20, 20), 3)
    screen.blit(text_surf, text_rect)
    
    button_w, button_h = 240, 60
    play_again_rect = pygame.Rect((WIDTH - button_w) // 2, HEIGHT // 2 + 20, button_w, button_h)
    m_pos = pygame.mouse.get_pos()
    color = BUTTON_HOVER_COLOR if play_again_rect.collidepoint(m_pos) else BUTTON_COLOR
    pygame.draw.rect(screen, color, play_again_rect, border_radius=10)
    pygame.draw.rect(screen, (0, 0, 0), play_again_rect, 2, border_radius=10)
    btn_text = font.render("Main Menu", True, (255, 255, 255))
    screen.blit(btn_text, btn_text.get_rect(center=play_again_rect.center))
    return play_again_rect

# --- ĐỒ HỌA MỚI CHO TÍNH NĂNG TẠM DỪNG ---
def draw_pause_button(screen, font):
    """Vẽ nút Tạm Dừng nhỏ gọn góc trên bên phải"""
    btn_w, btn_h = 130, 40
    pause_rect = pygame.Rect(WIDTH - btn_w - 25, 25, btn_w, btn_h)
    m_pos = pygame.mouse.get_pos()
    color = BUTTON_HOVER_COLOR if pause_rect.collidepoint(m_pos) else BUTTON_COLOR
    
    pygame.draw.rect(screen, color, pause_rect, border_radius=8)
    pygame.draw.rect(screen, LINE_COLOR, pause_rect, 2, border_radius=8)
    txt = font.render("Tạm Dừng", True, (255, 255, 255))
    screen.blit(txt, txt.get_rect(center=pause_rect.center))
    return pause_rect

def draw_pause_screen(screen, large_font, font):
    """Vẽ màn hình che khi game tạm dừng kèm 2 lựa chọn"""
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill(OVERLAY_COLOR)
    screen.blit(overlay, (0, 0))
    
    title_surf = large_font.render("TẠM DỪNG", True, BLACK_COLOR)
    screen.blit(title_surf, title_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 60)))
    
    btn_w, btn_h = 220, 55
    m_pos = pygame.mouse.get_pos()
    
    # Nút Tiếp Tục
    resume_rect = pygame.Rect((WIDTH - btn_w) // 2, HEIGHT // 2 + 10, btn_w, btn_h)
    c_resume = BUTTON_HOVER_COLOR if resume_rect.collidepoint(m_pos) else BUTTON_COLOR
    pygame.draw.rect(screen, c_resume, resume_rect, border_radius=10)
    pygame.draw.rect(screen, LINE_COLOR, resume_rect, 2, border_radius=10)
    txt_res = font.render("Tiếp tục", True, (255, 255, 255))
    screen.blit(txt_res, txt_res.get_rect(center=resume_rect.center))
    
    # Nút Quay Lại
    menu_rect = pygame.Rect((WIDTH - btn_w) // 2, HEIGHT // 2 + 80, btn_w, btn_h)
    c_menu = BUTTON_HOVER_COLOR if menu_rect.collidepoint(m_pos) else BUTTON_COLOR
    pygame.draw.rect(screen, c_menu, menu_rect, border_radius=10)
    pygame.draw.rect(screen, LINE_COLOR, menu_rect, 2, border_radius=10)
    txt_men = font.render("Quay lại Menu", True, (255, 255, 255))
    screen.blit(txt_men, txt_men.get_rect(center=menu_rect.center))
    
    if resume_rect.collidepoint(m_pos) or menu_rect.collidepoint(m_pos):
        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
    return resume_rect, menu_rect