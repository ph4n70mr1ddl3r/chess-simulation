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


class ChessGame:
    def __init__(self):
        self.board = [row[:] for row in INITIAL_BOARD]
        self.selected_square = None  # (row, col)
        self.legal_moves = []
        self.turn = 'white'  # 'white' or 'black'
        self.game_over = False
        self.message = ""
        
        # Initialize pygame
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Chess Simulation")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 32)
        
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
    
    def get_valid_moves(self, row, col):
        """Get valid moves for a piece at (row, col)."""
        piece = self.board[row][col]
        if piece == '--':
            return []
        
        piece_color = self.get_piece_color(piece)
        if piece_color != self.turn:
            return []
        
        moves = []
        # Simple movement - just one square forward for pawns as placeholder
        # In a full implementation, would need proper move generation
        
        if piece[1] == 'p':  # Pawn
            direction = -1 if piece_color == 'white' else 1
            start_row = 6 if piece_color == 'white' else 1
            
            # Move forward one square
            if 0 <= row + direction < 8 and self.board[row + direction][col] == '--':
                moves.append((row + direction, col))
                # Double push from starting position
                if row == start_row and self.board[row + 2 * direction][col] == '--':
                    moves.append((row + 2 * direction, col))
            
            # Captures (just forward-diagonal for simplicity)
            for dc in [-1, 1]:
                nc = col + dc
                nr = row + direction
                if 0 <= nr < 8 and 0 <= nc < 8:
                    target = self.board[nr][nc]
                    if target != '--' and self.get_piece_color(target) != piece_color:
                        moves.append((nr, nc))
        
        elif piece[1] == 'R':  # Rook
            moves.extend(self._slide_moves(row, col, [(-1, 0), (1, 0), (0, -1), (0, 1)]))
        elif piece[1] == 'N':  # Knight
            moves.extend(self._knight_moves(row, col))
        elif piece[1] == 'B':  # Bishop
            moves.extend(self._slide_moves(row, col, [(-1, -1), (-1, 1), (1, -1), (1, 1)]))
        elif piece[1] == 'Q':  # Queen
            moves.extend(self._slide_moves(row, col, [
                (-1, 0), (1, 0), (0, -1), (0, 1),
                (-1, -1), (-1, 1), (1, -1), (1, 1)
            ]))
        elif piece[1] == 'K':  # King
            moves.extend(self._king_moves(row, col))
        
        return moves
    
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
        """Make a move on the board."""
        from_row, from_col = from_sq
        to_row, to_col = to_sq
        
        piece = self.board[from_row][from_col]
        
        # Check if target has a piece we can capture
        captured = self.board[to_row][to_col]
        
        # Move the piece
        self.board[to_row][to_col] = piece
        self.board[from_row][from_col] = '--'
        
        # Switch turn
        self.turn = 'black' if self.turn == 'white' else 'white'
        
        self.message = f"Moved {PIECE_NAMES.get(piece, piece)} from {from_sq} to {to_sq}"
        return True
    
    def handle_click(self, pos):
        """Handle mouse click."""
        square = self.get_square_from_pos(pos)
        if square is None:
            return
        
        row, col = square
        
        if self.selected_square == square:
            # Deselect
            self.selected_square = None
            self.legal_moves = []
        else:
            # Select piece
            piece = self.board[row][col]
            piece_color = self.get_piece_color(piece)
            
            # Only select own pieces
            if piece_color == self.turn or piece == '--':
                self.selected_square = square
                self.legal_moves = self.get_valid_moves(row, col)
            else:
                # Select opponent piece (show possible moves anyway)
                self.selected_square = square
                self.legal_moves = self.get_valid_moves(row, col)
    
    def handle_key(self, key):
        """Handle keyboard input."""
        if key == pygame.K_z:
            # Undo last move (simple implementation)
            pass
        elif key == pygame.K_r:
            # Reset game
            self.__init__()
    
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
                            self.selected_square = None
                            self.legal_moves = []
                
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_r:
                        self.__init__()
            
            # Drawing
            self.screen.fill((0, 0, 0))  # Clear with black
            self.draw_board()
            
            # Turn indicator
            turn_text = self.font.render(f"Turn: {self.turn.capitalize()}", True, (255, 255, 255))
            self.screen.blit(turn_text, (10, HEIGHT - 50))
            
            # Instructions
            inst_text = self.font.render("Click piece to select, click square to move", True, (200, 200, 200))
            self.screen.blit(inst_text, (10, 10))
            
            # Message
            if self.message:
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