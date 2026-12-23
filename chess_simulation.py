import pygame
import sys

# Constants
WIDTH, HEIGHT = 640, 640
SQ_SIZE = WIDTH // 8
MAX_FPS = 60

# Colors
LIGHT_SQUARE = (238, 238, 210)
DARK_SQUARE = (118, 150, 86)
HIGHLIGHT = (255, 255, 0)
GAME_OVER_BG = (0, 0, 0, 200)  # Semi-transparent black for game over overlay

# Piece symbols (Unicode)
PIECE_SYMBOLS = {
    'wp': '♙', 'wN': '♘', 'wB': '♗', 'wR': '♖', 'wQ': '♕', 'wK': '♔',
    'bp': '♟', 'bN': '♞', 'bB': '♝', 'bR': '♜', 'bQ': '♛', 'bK': '♚'
}

# Piece names for display
PIECE_NAMES = {
    'wp': 'White Pawn', 'wN': 'White Knight', 'wB': 'White Bishop',
    'wR': 'White Rook', 'wQ': 'White Queen', 'wK': 'White King',
    'bp': 'Black Pawn', 'bN': 'Black Knight', 'bB': 'Black Bishop',
    'bR': 'Black Rook', 'bQ': 'Black Queen', 'bK': 'Black King'
}

# Move types for promotion
PROMOTION_PIECES = ['q', 'r', 'b', 'n']  # Queen, Rook, Bishop, Knight


# Initial board setup
INITIAL_BOARD = [
    ['wR', 'wN', 'wB', 'wQ', 'wK', 'wB', 'wN', 'wR'],
    ['wp', 'wp', 'wp', 'wp', 'wp', 'wp', 'wp', 'wp'],
    ['--', '--', '--', '--', '--', '--', '--', '--'],
    ['--', '--', '--', '--', '--', '--', '--', '--'],
    ['--', '--', '--', '--', '--', '--', '--', '--'],
    ['--', '--', '--', '--', '--', '--', '--', '--'],
    ['bp', 'bp', 'bp', 'bp', 'bp', 'bp', 'bp', 'bp'],
    ['br', 'bn', 'bb', 'bq', 'bk', 'bb', 'bn', 'br']
]


def is_square_attacked(board, row, col, color):
    """Check if a square is attacked by the given color.

    Iterates over all pieces of the given color to see if any can attack
    the specified square. Used for check/checkmate detection.
    """
    for r in range(8):
        for c in range(8):
            piece = board[r][c]
            piece_color_prefix = 'w' if color == 'white' else 'b'
            if piece != '--' and piece[0] == piece_color_prefix:
                piece_type = piece[1]
                if piece_type == 'p':
                    # Pawn attacks
                    direction = -1 if color == 'white' else 1
                    # Pawns attack diagonally forward
                    attacks = []
                    if 0 <= r + direction < 8:
                        if 0 <= c - 1 < 8:
                            attacks.append((r + direction, c - 1))
                        if 0 <= c + 1 < 8:
                            attacks.append((r + direction, c + 1))
                    for ar, ac in attacks:
                        if ar == row and ac == col:
                            return True
                elif piece_type.upper() == 'R':
                    # Rook slides
                    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                        for k in range(1, 8):
                            nr, nc = r + dr * k, c + dc * k
                            if not (0 <= nr < 8 and 0 <= nc < 8):
                                break
                            if nr == row and nc == col:
                                return True
                            if board[nr][nc] != '--':
                                break
                elif piece_type.upper() == 'N':
                    # Knight L-shaped moves
                    knight_offsets = [(-2, -1), (-2, 1), (-1, -2), (-1, 2),
                                      (1, -2), (1, 2), (2, -1), (2, 1)]
                    for dr, dc in knight_offsets:
                        nr, nc = r + dr, c + dc
                        if nr == row and nc == col:
                            return True
                elif piece_type.upper() == 'B':
                    # Bishop slides diagonally
                    for dr, dc in [(-1, -1), (-1, 1), (1, -1), (1, 1)]:
                        for k in range(1, 8):
                            nr, nc = r + dr * k, c + dc * k
                            if not (0 <= nr < 8 and 0 <= nc < 8):
                                break
                            if nr == row and nc == col:
                                return True
                            if board[nr][nc] != '--':
                                break
                elif piece_type.upper() == 'Q':
                    # Queen slides in all directions
                    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1),
                                   (-1, -1), (-1, 1), (1, -1), (1, 1)]:
                        for k in range(1, 8):
                            nr, nc = r + dr * k, c + dc * k
                            if not (0 <= nr < 8 and 0 <= nc < 8):
                                break
                            if nr == row and nc == col:
                                return True
                            if board[nr][nc] != '--':
                                break
                elif piece_type.upper() == 'K':
                    # King one-square moves
                    king_offsets = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
                    for dr, dc in king_offsets:
                        nr, nc = r + dr, c + dc
                        if nr == row and nc == col:
                            return True
    return False


def is_in_check(board, color):
    """Check if the king of the given color is in check."""
    # Find the king's position (board stores 'wK' / 'bK', not 'whiteK' / 'blackK')
    king_row, king_col = None, None
    king_piece = 'wK' if color == 'white' else 'bK'
    for r in range(8):
        for c in range(8):
            if board[r][c] == king_piece:
                king_row, king_col = r, c
                break
        if king_row is not None:
            break

    if king_row is None:
        return False

    # Check if the king square is attacked by the opponent
    opponent = 'black' if color == 'white' else 'white'
    return is_square_attacked(board, king_row, king_col, opponent)


def is_stalemate(board, color):
    """Check if the given color is in stalemate (no legal moves and not in check)."""
    # Generate all legal moves for the color
    piece_color_prefix = 'w' if color == 'white' else 'b'
    for r in range(8):
        for c in range(8):
            piece = board[r][c]
            if piece != '--' and piece[0] == piece_color_prefix:
                moves = get_valid_moves_simple(board, r, c, color)
                for move in moves:
                    # Make the move temporarily
                    to_r, to_c = move
                    target = board[to_r][to_c]
                    board[to_r][to_c] = piece
                    board[r][c] = '--'

                    # Check if the move leaves the king in check
                    if not is_in_check(board, color):
                        # Undo the move
                        board[r][c] = piece
                        board[to_r][to_c] = target
                        return False

                    # Undo the move
                    board[r][c] = piece
                    board[to_r][to_c] = target

    # No legal moves found that avoid check.
    # If the king is in check, it's checkmate; if not, it's stalemate.
    return not is_in_check(board, color)


def get_valid_moves_simple(board, row, col, color):
    """Get valid moves for a piece at (row, col) for the given color.

    This is a simplified version of get_valid_moves that takes the board
    and color as parameters, used for check/stalemate detection.
    All move generation logic is inline - no external helper functions.
    """
    piece = board[row][col]
    if piece == '--':
        return []

    piece_color = 'white' if piece[0] == 'w' else 'black'
    if piece_color != color:
        return []

    moves = []
    piece_type = piece[1]

    if piece_type == 'p':  # Pawn
        # Direction: white pawns move toward row 0, black pawns toward row 7
        direction = -1 if color == 'white' else 1
        # Starting row matches INITIAL_BOARD: white pawns at row 1, black pawns at row 6
        start_row = 1 if color == 'white' else 6

        # Move forward one square
        if 0 <= row + direction < 8 and board[row + direction][col] == '--':
            moves.append((row + direction, col))
            # Double push from starting position (only if within bounds)
            if row == start_row and 0 <= row + 2 * direction < 8 and board[row + 2 * direction][col] == '--':
                moves.append((row + 2 * direction, col))

        # Captures (forward-diagonal)
        for dc in [-1, 1]:
            nc = col + dc
            nr = row + direction
            if 0 <= nr < 8 and 0 <= nc < 8:
                target = board[nr][nc]
                if target != '--' and (target[0] != color):
                    moves.append((nr, nc))

    elif piece_type.upper() == 'R':  # Rook
        # Slide in four orthogonal directions
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            r, c = row + dr, col + dc
            while 0 <= r < 8 and 0 <= c < 8:
                target = board[r][c]
                if target == '--':
                    moves.append((r, c))
                else:
                    target_color = 'white' if target[0] == 'w' else 'black'
                    if target_color != color:
                        moves.append((r, c))
                    break
                r += dr
                c += dc

    elif piece_type.upper() == 'N':  # Knight
        # Knight L-shaped moves
        knight_offsets = [(-2, -1), (-2, 1), (-1, -2), (-1, 2),
                          (1, -2), (1, 2), (2, -1), (2, 1)]
        for dr, dc in knight_offsets:
            r, c = row + dr, col + dc
            if 0 <= r < 8 and 0 <= c < 8:
                target = board[r][c]
                if target == '--':
                    moves.append((r, c))
                else:
                    target_color = 'white' if target[0] == 'w' else 'black'
                    if target_color != color:
                        moves.append((r, c))

    elif piece_type.upper() == 'B':  # Bishop
        # Slide in four diagonal directions
        for dr, dc in [(-1, -1), (-1, 1), (1, -1), (1, 1)]:
            r, c = row + dr, col + dc
            while 0 <= r < 8 and 0 <= c < 8:
                target = board[r][c]
                if target == '--':
                    moves.append((r, c))
                else:
                    target_color = 'white' if target[0] == 'w' else 'black'
                    if target_color != color:
                        moves.append((r, c))
                    break
                r += dr
                c += dc

    elif piece_type.upper() == 'Q':  # Queen
        # Slide in all eight directions
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1),
                       (-1, -1), (-1, 1), (1, -1), (1, 1)]:
            r, c = row + dr, col + dc
            while 0 <= r < 8 and 0 <= c < 8:
                target = board[r][c]
                if target == '--':
                    moves.append((r, c))
                else:
                    target_color = 'white' if target[0] == 'w' else 'black'
                    if target_color != color:
                        moves.append((r, c))
                    break
                r += dr
                c += dc

    elif piece_type.upper() == 'K':  # King
        # King one-square moves in any direction
        king_offsets = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
        for dr, dc in king_offsets:
            r, c = row + dr, col + dc
            if 0 <= r < 8 and 0 <= c < 8:
                target = board[r][c]
                if target == '--':
                    moves.append((r, c))
                else:
                    target_color = 'white' if target[0] == 'w' else 'black'
                    if target_color != color:
                        moves.append((r, c))

    return moves


class ChessGame:
    def __init__(self):
        self.board = [row[:] for row in INITIAL_BOARD]
        self.selected_square = None  # (row, col)
        self.legal_moves = []
        self.turn = 'white'  # 'white' or 'black'
        self.game_over = False
        self.message = ""
        self.move_history = []  # Stack for undo functionality
        self.promoting = False  # Pawn promotion in progress
        self.promotion_piece = 'q'  # Piece to promote to ('q', 'r', 'b', 'k')
        self.promotion_to_sq = None  # Target square for pawn promotion
        # Castling tracking
        self.king_has_moved = {'white': False, 'black': False}
        self.rook_has_moved = {'white': {'king': False, 'queen': False},
                                 'black': {'king': False, 'queen': False}}
        
        # Initialize pygame
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Chess Simulation")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 32)
        
        # Pre-render static text elements
        self.inst_text = self.font.render("Click piece to select, click square to move", True, (200, 200, 200))
        self.inst_text_rect = self.inst_text.get_rect(topleft=(10, 10))
        
    def draw_board(self):
        """Draw the chess board."""
        for row in range(8):
            for col in range(8):
                color = LIGHT_SQUARE if (row + col) % 2 == 0 else DARK_SQUARE
                rect = pygame.Rect(col * SQ_SIZE, row * SQ_SIZE, SQ_SIZE, SQ_SIZE)
                pygame.draw.rect(self.screen, color, rect)
                
                # Highlight selected square
                if self.selected_square and (row, col) == self.selected_square:
                    pygame.draw.rect(self.screen, HIGHLIGHT, rect, 3)
                    
                # Highlight legal moves
                if self.selected_square and (row, col) in self.legal_moves:
                    surf = pygame.Surface((SQ_SIZE, SQ_SIZE), pygame.SRCALPHA)
                    surf.fill((255, 255, 0, 100))
                    self.screen.blit(surf, rect.topleft)
                    
                # Draw piece
                piece = self.board[row][col]
                if piece != '--':
                    symbol = PIECE_SYMBOLS.get(piece, '')
                    if symbol:
                        text = self.font.render(symbol, True, (0, 0, 0))
                        text_rect = text.get_rect(center=(col * SQ_SIZE + SQ_SIZE // 2, row * SQ_SIZE + SQ_SIZE // 2))
                        self.screen.blit(text, text_rect)
    
    def get_square_from_pos(self, pos):
        """Convert mouse position to board square."""
        x, y = pos
        col = x // SQ_SIZE
        row = y // SQ_SIZE
        if 0 <= row < 8 and 0 <= col < 8:
            return (row, col)
        return None
    
    def get_piece_color(self, piece):
        """Get the color of a piece ('white' or 'black')."""
        if piece == '--':
            return None
        return 'white' if piece[0] == 'w' else 'black'

    def is_in_check_after_move(self, color):
        """Check if the king of the given color is in check after a move.
        
        Finds the king position and uses is_square_attacked to check if it's
        attacked by the opponent.
        """
        # Find the king's position
        king_row, king_col = None, None
        for r in range(8):
            for c in range(8):
                piece = self.board[r][c]
                if piece != '--' and piece[0] == ('w' if color == 'white' else 'b') and piece[1] == 'K':
                    king_row, king_col = r, c
                    break
            if king_row is not None:
                break
        
        if king_row is None:
            return True  # No king found, assume in check
        
        # Check if the king square is attacked by the opponent
        opponent = 'black' if color == 'white' else 'white'
        return is_square_attacked(self.board, king_row, king_col, opponent)
    
    def get_valid_moves(self, row, col):
        """Get valid moves for a piece at (row, col).
        
        Returns only moves that do not leave the king in check,
        following standard chess rules.
        """
        piece = self.board[row][col]
        if piece == '--':
            return []
        
        piece_color = self.get_piece_color(piece)
        if piece_color != self.turn:
            return []
        
        # First, get all regular moves for the piece
        all_moves = []
        
        if piece[1] == 'p':  # Pawn
            direction = -1 if piece_color == 'white' else 1
            # Starting row matches INITIAL_BOARD: white pawns at row 1, black pawns at row 6
            start_row = 1 if piece_color == 'white' else 6
            
            # Move forward one square
            if 0 <= row + direction < 8 and self.board[row + direction][col] == '--':
                all_moves.append((row + direction, col))
                # Double push from starting position (only if within bounds)
                if row == start_row and 0 <= row + 2 * direction < 8 and self.board[row + 2 * direction][col] == '--':
                    all_moves.append((row + 2 * direction, col))
            
            # Captures (just forward-diagonal for simplicity)
            for dc in [-1, 1]:
                nc = col + dc
                nr = row + direction
                if 0 <= nr < 8 and 0 <= nc < 8:
                    target = self.board[nr][nc]
                    if target != '--' and self.get_piece_color(target) != piece_color:
                        all_moves.append((nr, nc))
        
        elif piece[1] == 'R':  # Rook
            all_moves.extend(self._slide_moves(row, col, [(-1, 0), (1, 0), (0, -1), (0, 1)]))
        elif piece[1] == 'N':  # Knight
            all_moves.extend(self._knight_moves(row, col))
        elif piece[1] == 'B':  # Bishop
            all_moves.extend(self._slide_moves(row, col, [(-1, -1), (-1, 1), (1, -1), (1, 1)]))
        elif piece[1] == 'Q':  # Queen
            all_moves.extend(self._slide_moves(row, col, [
                (-1, 0), (1, 0), (0, -1), (0, 1),
                (-1, -1), (-1, 1), (1, -1), (1, 1)
            ]))
        elif piece[1] == 'K':  # King
            all_moves.extend(self._king_moves(row, col))
            
            # Add castling moves
            # Conditions: king and rook haven't moved, no pieces between them, king not in check
            if not self.king_has_moved[piece_color]:
                # King-side castling
                if not self.rook_has_moved[piece_color]['king']:
                    # Check squares between king and king-side rook are empty
                    # White: king at (7,4), rook at (7,7), check (7,5) and (7,6)
                    # Black: king at (0,4), rook at (0,7), check (0,5) and (0,6)
                    king_col = col
                    path_clear = True
                    for c in range(king_col + 1, 7):  # squares between king and rook
                        if self.board[row][c] != '--':
                            path_clear = False
                            break
                    if path_clear:
                        # King moves two squares toward rook
                        castling_king_move = (row, king_col + 2)
                        if castling_king_move not in all_moves:
                            all_moves.append(castling_king_move)
                
                # Queen-side castling
                if not self.rook_has_moved[piece_color]['queen']:
                    # Check squares between king and queen-side rook are empty
                    # White: king at (7,4), rook at (7,0), check squares 1,2,3
                    # Black: king at (0,4), rook at (0,0), check squares 1,2,3
                    king_col = col
                    path_clear = True
                    for c in range(1, king_col):  # squares between king and queen-side rook
                        if self.board[row][c] != '--':
                            path_clear = False
                            break
                    if path_clear:
                        # King moves two squares toward queen-side rook
                        castling_king_move = (row, king_col - 2)
                        if castling_king_move not in all_moves:
                            all_moves.append(castling_king_move)
        
        # Now filter out moves that leave the king in check
        valid_moves = []
        for move in all_moves:
            to_r, to_c = move
            # Save the current board state
            moving_piece = self.board[row][col]
            target_piece = self.board[to_r][to_c]
            
            # Make the move
            self.board[to_r][to_c] = moving_piece
            self.board[row][col] = '--'
            
            # Check if the king is in check after the move
            not_in_check = not self.is_in_check_after_move(piece_color)
            
            # Undo the move
            self.board[row][col] = moving_piece
            self.board[to_r][to_c] = target_piece
            
            if not_in_check:
                valid_moves.append(move)
        
        return valid_moves
    
    def _slide_moves(self, row, col, directions):
        """Slide in given directions until hitting a piece or board edge."""
        moves = []
        for dr, dc in directions:
            r, c = row + dr, col + dc
            while 0 <= r < 8 and 0 <= c < 8:
                target = self.board[r][c]
                if target == '--':
                    moves.append((r, c))
                else:
                    # Can capture opponent piece
                    if self.get_piece_color(target) != self.get_piece_color(self.board[row][col]):
                        moves.append((r, c))
                    break
                r += dr
                c += dc
        return moves
    
    def _knight_moves(self, row, col):
        """Knight L-shaped moves."""
        moves = []
        knight_offsets = [(-2, -1), (-2, 1), (-1, -2), (-1, 2),
                          (1, -2), (1, 2), (2, -1), (2, 1)]
        for dr, dc in knight_offsets:
            r, c = row + dr, col + dc
            if 0 <= r < 8 and 0 <= c < 8:
                target = self.board[r][c]
                if target == '--' or self.get_piece_color(target) != self.get_piece_color(self.board[row][col]):
                    moves.append((r, c))
        return moves
    
    def _king_moves(self, row, col):
        """King one-square moves in any direction."""
        moves = []
        king_offsets = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
        for dr, dc in king_offsets:
            r, c = row + dr, col + dc
            if 0 <= r < 8 and 0 <= c < 8:
                target = self.board[r][c]
                if target == '--' or self.get_piece_color(target) != self.get_piece_color(self.board[row][col]):
                    moves.append((r, c))
        return moves
    
    def make_move(self, from_sq, to_sq):
        """Make a move on the board.
        
        Validates the move is legal, then executes it and records it
        in the move history for undo support.
        """
        from_row, from_col = from_sq
        to_row, to_col = to_sq
        
        piece = self.board[from_row][from_col]
        
        # Validate the move is in legal moves
        if to_sq not in self.legal_moves:
            self.message = f"Invalid move: {from_sq} to {to_sq}"
            return False
        
        # Capture piece if present
        captured = self.board[to_row][to_col]
        
        # Move the piece
        self.board[to_row][to_col] = piece
        self.board[from_row][from_col] = '--'
        
        # Handle castling: if king moves 2 squares, also move the rook
        rook_piece = None
        rook_moved = False
        rook_from = None
        rook_to = None
        if piece[1] == 'K' and abs(to_col - from_col) == 2:
            # Castling: move the rook
            if to_col == from_col + 2:  # kingside (king moves right 2 squares)
                rook_piece = self.board[from_row][7]
                if rook_piece != '--':
                    rook_from = (from_row, 7)
                    rook_to = (from_row, 5)
                    self.board[from_row][5] = rook_piece
                    self.board[from_row][7] = '--'
                    rook_moved = True
            elif to_col == from_col - 2:  # queenside (king moves left 2 squares)
                rook_piece = self.board[from_row][0]
                if rook_piece != '--':
                    rook_from = (from_row, 0)
                    rook_to = (from_row, 3)
                    self.board[from_row][3] = rook_piece
                    self.board[from_row][0] = '--'
                    rook_moved = True
        
        # Record move in history for undo
        undo_info = {
            'from': from_sq,
            'to': to_sq,
            'piece': piece,
            'captured': captured,
            'promoted_from': None,
            'rook_from': rook_from,
            'rook_to': rook_to,
            'rook_moved': rook_moved,
            'rook_piece': rook_piece if rook_moved else None
        }
        self.move_history.append(undo_info)
        
        # Handle pawn promotion
        piece_type = piece[1]
        piece_color = self.get_piece_color(piece)
        if piece_type == 'p':
            # Promote when pawn reaches the far rank
            # White pawn promotes on rank 8 (row 0), black pawn on rank 1 (row 7)
            if (piece_color == 'white' and to_row == 0) or (piece_color == 'black' and to_row == 7):
                # Set promoting state - user will choose promotion piece
                self.promoting = True
                self.promotion_piece = 'q'  # Default to Queen
                self.promotion_to_sq = (to_row, to_col)
                self.message = f"Pawn promotion - choose piece"
        else:
            self.message = f"Moved {PIECE_NAMES.get(piece, piece)} from {from_sq} to {to_sq}"
        
        # Track king and rook moves for castling
        if piece[1] == 'K':
            self.king_has_moved[piece_color] = True
        if piece[1] == 'R':
            # Determine which rook moved (king-side or queen-side)
            if from_col == 0:
                self.rook_has_moved[piece_color]['queen'] = True
            elif from_col == 7:
                self.rook_has_moved[piece_color]['king'] = True
        
        # Switch turn
        self.turn = 'black' if self.turn == 'white' else 'white'
        
        # Clear legal moves and selected square
        self.legal_moves = []
        self.selected_square = None
        
        # Check for game over conditions
        self._check_game_over()
        
        return True
    
    def _check_game_over(self):
        """Check for checkmate, stalemate, or draw conditions."""
        current_color = self.turn
        
        # Check if the current player is in checkmate
        if is_in_check(self.board, current_color):
            # Player is in check - check if they have any legal moves
            has_legal_moves = False
            for r in range(8):
                for c in range(8):
                    piece = self.board[r][c]
                    if piece != '--' and self.get_piece_color(piece) == current_color:
                        moves = self.get_valid_moves(r, c)
                        for move in moves:
                            # Simulate the move
                            to_r, to_c = move
                            target = self.board[to_r][to_c]
                            self.board[to_r][to_c] = piece
                            self.board[r][c] = '--'
                            
                            # Check if king is still in check after the move
                            if not is_in_check(self.board, current_color):
                                has_legal_moves = True
                                # Undo the move
                                self.board[r][c] = piece
                                self.board[to_r][to_c] = target
                                break
                            
                            # Undo the move
                            self.board[r][c] = piece
                            self.board[to_r][to_c] = target
                        
                        if has_legal_moves:
                            break
                
                if has_legal_moves:
                    break
            
            if not has_legal_moves:
                # Checkmate!
                self.game_over = True
                winner = 'black' if current_color == 'white' else 'white'
                self.message = f"Checkmate! {winner.capitalize()} wins!"
        elif is_stalemate(self.board, current_color):
            # Stalemate - no legal moves and not in check
            self.game_over = True
            self.message = "Stalemate! Game drawn."
    
    def undo_move(self):
        """Undo the last move from the move history."""
        if not self.move_history:
            self.message = "No moves to undo."
            return False
        
        move = self.move_history.pop()
        from_sq = move['from']
        to_sq = move['to']
        piece = move['piece']
        captured = move['captured']
        rook_from = move.get('rook_from')
        rook_to = move.get('rook_to')
        rook_moved = move.get('rook_moved', False)
        
        from_row, from_col = from_sq
        to_row, to_col = to_sq
        
        # Restore the piece to its original square
        self.board[from_row][from_col] = piece
        # Remove the piece from the destination square
        self.board[to_row][to_col] = captured
        
        # Restore the rook if it moved during castling
        if rook_moved and rook_from and rook_to:
            from_r, from_c = rook_from
            to_r, to_c = rook_to
            # Move the rook back to its original square
            self.board[from_r][from_c] = rook_piece
            self.board[to_r][to_c] = '--'
        
        # Switch turn back
        self.turn = 'black' if self.turn == 'white' else 'white'
        
        # Clear legal moves and selected square
        self.legal_moves = []
        self.selected_square = None
        
        # Update message
        self.message = f"Undid {PIECE_NAMES.get(piece, piece)} from {from_sq} to {to_sq}"
        
        # Re-check game over state since turn changed
        self._check_game_over()
        
        return True
    
    def reset_game(self):
        """Reset the game to the initial state."""
        self.board = [row[:] for row in INITIAL_BOARD]
        self.selected_square = None
        self.legal_moves = []
        self.turn = 'white'
        self.game_over = False
        self.message = ""
        self.move_history = []
        self.promoting = False
        self.promotion_piece = 'q'  # Piece to promote to ('q', 'r', 'b', 'n')
        self.promotion_to_sq = None  # Target square for pawn promotion
        # Castling tracking
        self.king_has_moved = {'white': False, 'black': False}
        self.rook_has_moved = {'white': {'king': False, 'queen': False},
                                 'black': {'king': False, 'queen': False}}
    
    def handle_click(self, pos):
        """Handle mouse click."""
        square = self.get_square_from_pos(pos)
        if square is None:
            return
        
        row, col = square
        
        if self.promoting:
            # Promotion in progress - choose promotion piece by clicking
            # on an existing piece (its type determines the promotion piece)
            piece = self.board[row][col]
            if piece != '--':
                # The pawn is still on the promotion square; its color
                # determines the promoted piece's color
                pr, pc = self.promotion_to_sq
                pawn = self.board[pr][pc]
                if pawn not in ('--',) and pawn[0] in ('w', 'b'):
                    color_prefix = pawn[0]
                else:
                    # Fallback: use current turn
                    color_prefix = 'w' if self.turn == 'white' else 'b'
                # Map the clicked piece type to a promotion piece type
                piece_type = piece[1].lower()
                if piece_type in PROMOTION_PIECES:
                    self.promotion_piece = piece_type
                else:
                    # Default to Queen
                    self.promotion_piece = 'q'
                # Replace the pawn with the promoted piece
                self.board[pr][pc] = color_prefix + self.promotion_piece.upper()
                self.promoting = False
                promoted_name = PIECE_NAMES.get(
                    color_prefix + self.promotion_piece.upper(), self.promotion_piece
                )
                self.message = f"Promoted to {promoted_name}"
            else:
                self.message = "Click on a piece to promote to"
            return
        
        if self.selected_square == square:
            # Deselect
            self.selected_square = None
            self.legal_moves = []
        else:
            # Select piece
            piece = self.board[row][col]
            piece_color = self.get_piece_color(piece)
            
            # Only select own pieces or empty squares (for deselect)
            if piece_color == self.turn:
                self.selected_square = square
                self.legal_moves = self.get_valid_moves(row, col)
            elif piece == '--':
                # Empty square but something was selected - try to move
                if self.selected_square is not None:
                    # Try to make a move to this square
                    if square in self.legal_moves:
                        # Check if pawn promotion (make_move will set promoting state)
                        self.make_move(self.selected_square, square)
                    else:
                        # Deselect since the move is invalid
                        self.selected_square = None
                        self.legal_moves = []
            else:
                # Opponent piece - cannot move opponent pieces
                # If own piece was selected, deselect; otherwise show info message
                if self.selected_square is not None:
                    self.selected_square = None
                    self.legal_moves = []
                    self.message = "Cannot move opponent pieces"
                else:
                    self.message = "Opponent's piece selected"
    
    def run(self):
        """Main game loop."""
        running = True
        
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    pos = pygame.mouse.get_pos()
                    self.handle_click(pos)
                    
                    # If we have a selected square with legal moves, try to make a move
                    if self.selected_square and self.legal_moves:
                        # Check if click is on a legal move
                        square = self.get_square_from_pos(pos)
                        if square in self.legal_moves:
                            self.make_move(self.selected_square, square)
                
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_z:
                        self.undo_move()
                    elif event.key == pygame.K_r:
                        self.reset_game()
            
            # Drawing
            self.screen.fill((0, 0, 0))  # Clear with black
            self.draw_board()
            
            # Highlight game over
            if self.game_over:
                overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                overlay.fill(GAME_OVER_BG)
                self.screen.blit(overlay, (0, 0))
                
                # Game over text
                go_font = pygame.font.Font(None, 64)
                go_text = go_font.render(self.message, True, (255, 255, 0))
                go_rect = go_text.get_rect(center=(WIDTH // 2, HEIGHT // 2))
                self.screen.blit(go_text, go_rect)
                
                # Restart instruction
                restart_font = pygame.font.Font(None, 32)
                restart_text = restart_font.render("Press R to restart or Z to undo", True, (255, 255, 255))
                restart_rect = restart_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 50))
                self.screen.blit(restart_text, restart_rect)
            else:
                # Turn indicator
                turn_text = self.font.render(f"Turn: {self.turn.capitalize()}", True, (255, 255, 255))
                self.screen.blit(turn_text, (10, HEIGHT - 50))
            
            # Instructions
            self.screen.blit(self.inst_text, self.inst_text_rect)
            
            # Message
            if self.message and not self.game_over:
                msg_text = self.font.render(self.message, True, (255, 255, 0))
                self.screen.blit(msg_text, (10, HEIGHT - 100))
                
            pygame.display.flip()
            self.clock.tick(MAX_FPS)
        
        pygame.quit()
        sys.exit()


def main():
    game = ChessGame()
    game.run()


if __name__ == "__main__":
    main()