# constants.py
import pygame

CELL_SIZE = 60
COLS = 9
ROWS = 10

# Cấu hình lề mới giúp bàn cờ căn giữa hoàn hảo
MARGIN_X = 80
MARGIN_Y = 100  

WIDTH = (COLS - 1) * CELL_SIZE + (2 * MARGIN_X)    # Cửa sổ rộng chính xác 640px
HEIGHT = (ROWS - 1) * CELL_SIZE + MARGIN_Y + 80    # Cửa sổ cao chính xác 720px

# Màu sắc
WOOD_COLOR = (222, 184, 135)
LINE_COLOR = (0, 0, 0)
RED_COLOR = (200, 0, 0)
BLACK_COLOR = (50, 50, 50)
HIGHLIGHT_COLOR = (0, 255, 0)
BUTTON_COLOR = (70, 130, 180)
BUTTON_HOVER_COLOR = (100, 149, 237)
OVERLAY_COLOR = (255, 255, 255, 180)