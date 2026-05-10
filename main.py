import pygame
import chess
import chess.engine
import os

PATH_STOCKFISH = os.path.join(os.getcwd(), "stockfish", "stockfish-windows-x86-64-avx2.exe")

pygame.init()
pygame.mixer.init()
WIDTH, HEIGHT = 600, 800
BOARD_SIZE = 600
SQ_SIZE = BOARD_SIZE // 8

# Warna
WARNA_BG_BAWAH = (38, 36, 33)
WARNA_TERANG = (235, 235, 208)
WARNA_GELAP = (119, 149, 86)
WARNA_PILIH = (186, 202, 68)
WARNA_SKAK = (255, 80, 80)

UNICODE_PIECES = {
    "K": "♔", "Q": "♕", "R": "♖", "B": "♗", "N": "♘", "P": "♙",
    "k": "♚", "q": "♛", "r": "♜", "b": "♝", "n": "♞", "p": "♟"
}

FONT_PIECE = pygame.font.SysFont("Segoe UI Symbol", SQ_SIZE - 10)
FONT_INFO = pygame.font.SysFont("Arial", 22, bold=True)
FONT_MENU = pygame.font.SysFont("Arial", 45, bold=True)
FONT_WIN = pygame.font.SysFont("Arial", 30, bold=True)

try:
    SOUND_MOVE = pygame.mixer.Sound("move.wav")
except:
    SOUND_MOVE = None

def get_captured_pieces(board):
    start = {'P': 8, 'N': 2, 'B': 2, 'R': 2, 'Q': 1, 'p': 8, 'n': 2, 'b': 2, 'r': 2, 'q': 1}
    curr = {}
    for sq in chess.SQUARES:
        p = board.piece_at(sq)
        if p: curr[p.symbol()] = curr.get(p.symbol(), 0) + 1
    cw, cb = [], []
    for s, count in start.items():
        lost = count - curr.get(s, 0)
        for _ in range(lost):
            if s.isupper(): cw.append(s)
            else: cb.append(s)
    return cw, cb

def format_waktu(detik):
    m, s = divmod(int(max(0, detik)), 60)
    return f"{m:02d}:{s:02d}"

def gambar_papan(screen, board, selected_sq, legal_moves, mode_lawan):
    # Logika Rotasi: HANYA berputar jika PVP dan giliran Hitam
    putar = (mode_lawan == "PVP" and board.turn == chess.BLACK)
    king_sq = board.king(board.turn) if board.is_check() else None
    for r in range(8):
        for c in range(8):
            square = chess.square(7-c, r) if putar else chess.square(c, 7-r)
            warna = WARNA_TERANG if (r + c) % 2 == 0 else WARNA_GELAP
            if selected_sq == square: warna = WARNA_PILIH
            if square == king_sq: warna = WARNA_SKAK
            pygame.draw.rect(screen, warna, (c * SQ_SIZE, r * SQ_SIZE, SQ_SIZE, SQ_SIZE))
            if square in legal_moves:
                s = pygame.Surface((SQ_SIZE, SQ_SIZE), pygame.SRCALPHA)
                pygame.draw.circle(s, (0, 0, 0, 40), (SQ_SIZE // 2, SQ_SIZE // 2), 10)
                screen.blit(s, (c * SQ_SIZE, r * SQ_SIZE))
            piece = board.piece_at(square)
            if piece:
                txt = FONT_PIECE.render(UNICODE_PIECES[piece.symbol()], True, (255, 255, 255) if piece.color == chess.WHITE else (0, 0, 0))
                screen.blit(txt, txt.get_rect(center=(c * SQ_SIZE + SQ_SIZE // 2, r * SQ_SIZE + SQ_SIZE // 2)))

def gambar_info(screen, board, wp, wh):
    pygame.draw.rect(screen, WARNA_BG_BAWAH, (0, BOARD_SIZE, WIDTH, 200))
    th = FONT_INFO.render(f"HITAM: {format_waktu(wh)}", True, (255, 255, 255))
    tp = FONT_INFO.render(f"PUTIH: {format_waktu(wp)}", True, (255, 255, 255))
    screen.blit(th, (20, BOARD_SIZE + 20))
    screen.blit(tp, (WIDTH - 150, BOARD_SIZE + 20))
    cw, cb = get_captured_pieces(board)
    for i, p in enumerate(cb): screen.blit(FONT_PIECE.render(UNICODE_PIECES[p], True, (0, 0, 0)), (20 + (i * 20), BOARD_SIZE + 60))
    for i, p in enumerate(cw): screen.blit(FONT_PIECE.render(UNICODE_PIECES[p], True, (255, 255, 255)), (WIDTH - 40 - (i * 20), BOARD_SIZE + 100))

def main():
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Chess Pro - Stockfish AI")
    board = chess.Board()
    clock = pygame.time.Clock()

    # Inisialisasi Engine Stockfish
    try:
        engine = chess.engine.SimpleEngine.popen_uci(PATH_STOCKFISH)
        print("Stockfish Berhasil Dimuat!")
    except Exception as e:
        print(f"ERROR: Stockfish tidak ditemukan di {PATH_STOCKFISH}")
        engine = None

    status = "MENU_AWAL"
    mode_lawan = ""
    selected_sq, legal_moves, w_p, w_h, hasil = None, [], 0, 0, ""

    btn_menu_rect = pygame.Rect(WIDTH // 2 - 125, HEIGHT // 2 + 30, 250, 50)
    btn_exit_rect = pygame.Rect(WIDTH // 2 - 125, HEIGHT // 2 + 100, 250, 50)

    while True:
        dt = clock.tick(60) / 1000.0
        pos = pygame.mouse.get_pos()

        # --- LOGIKA OTOMATIS BOT (DILUAR EVENT LOOP) ---
        if status == "GAME" and mode_lawan == "BOT" and board.turn == chess.BLACK and not board.is_game_over():
            if engine:
                # Memberi sedikit delay agar tidak terlalu instan
                pygame.display.flip()
                result = engine.play(board, chess.engine.Limit(time=0.5))
                board.push(result.move)
                if SOUND_MOVE: SOUND_MOVE.play()
                selected_sq, legal_moves = None, []

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                if engine: engine.quit()
                pygame.quit(); return

            if status == "MENU_AWAL":
                screen.fill(WARNA_BG_BAWAH)
                t_judul = FONT_MENU.render("CATUR PYTHON", True, (255, 255, 255))
                screen.blit(t_judul, t_judul.get_rect(center=(WIDTH // 2, 100)))
                b_pvp = pygame.Rect(WIDTH // 2 - 125, 250, 250, 60); b_bot = pygame.Rect(WIDTH // 2 - 125, 330, 250, 60); b_exit = pygame.Rect(WIDTH // 2 - 125, 410, 250, 60)
                for b, t, c in [(b_pvp, "2 PEMAIN (PVP)", (129, 182, 76)), (b_bot, "STOCKFISH BOT", (200, 150, 50)), (b_exit, "KELUAR", (200, 50, 50))]:
                    pygame.draw.rect(screen, c, b, border_radius=10)
                    r_t = FONT_INFO.render(t, True, (255, 255, 255)); screen.blit(r_t, r_t.get_rect(center=b.center))
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if b_pvp.collidepoint(pos): mode_lawan = "PVP"; status = "MENU_WAKTU"
                    if b_bot.collidepoint(pos): mode_lawan = "BOT"; status = "MENU_WAKTU"
                    if b_exit.collidepoint(pos): pygame.quit(); return

            elif status == "MENU_WAKTU":
                screen.fill(WARNA_BG_BAWAH)
                m1, m2, m3 = pygame.Rect(WIDTH // 2 - 100, 250, 200, 50), pygame.Rect(WIDTH // 2 - 100, 330, 200, 50), pygame.Rect(WIDTH // 2 - 100, 410, 200, 50)
                for m, t, c in [(m1, "RAPID (10M)", (129, 182, 76)), (m2, "BLITZ (3M)", (200, 150, 50)), (m3, "BULLET (1M)", (200, 50, 50))]:
                    pygame.draw.rect(screen, c, m, border_radius=8)
                    r_t = FONT_INFO.render(t, True, (255, 255, 255)); screen.blit(r_t, r_t.get_rect(center=m.center))
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if m1.collidepoint(pos): w_p = w_h = 600; status = "GAME"; board.reset()
                    if m2.collidepoint(pos): w_p = w_h = 180; status = "GAME"; board.reset()
                    if m3.collidepoint(pos): w_p = w_h = 60; status = "GAME"; board.reset()

            elif status == "GAME":
                # User tidak bisa klik bidak jika giliran BOT
                if mode_lawan == "BOT" and board.turn == chess.BLACK:
                    continue

                if event.type == pygame.MOUSEBUTTONDOWN:
                    c, r = pos[0] // SQ_SIZE, pos[1] // SQ_SIZE
                    if r < 8:
                        # Logika Input sesuai Rotasi (Flip hanya di PVP)
                        sq = chess.square(7-c, r) if (mode_lawan == "PVP" and board.turn == chess.BLACK) else chess.square(c, 7-r)
                        if sq in legal_moves:
                            move = chess.Move(selected_sq, sq)
                            if board.piece_at(selected_sq).piece_type == chess.PAWN and chess.square_rank(sq) in [0, 7]: move.promotion = chess.QUEEN
                            board.push(move)
                            if SOUND_MOVE: SOUND_MOVE.play()
                            selected_sq, legal_moves = None, []
                        else:
                            p = board.piece_at(sq)
                            if p and p.color == board.turn:
                                selected_sq = sq
                                legal_moves = [m.to_square for m in board.legal_moves if m.from_square == sq]
                            else: selected_sq, legal_moves = None, []

            elif status == "GAMEOVER":
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if btn_menu_rect.collidepoint(pos): status = "MENU_AWAL"
                    if btn_exit_rect.collidepoint(pos):
                        if engine: engine.quit()
                        pygame.quit(); return

        if status == "GAME":
            if board.turn == chess.WHITE: w_p -= dt
            else: w_h -= dt
            if w_p <= 0 or w_h <= 0 or board.is_game_over():
                res = board.result()
                if w_p <= 0: hasil = "HITAM MENANG (WAKTU)"
                elif w_h <= 0: hasil = "PUTIH MENANG (WAKTU)"
                else: hasil = "PUTIH MENANG" if res == "1-0" else "HITAM MENANG" if res == "0-1" else "REMIS"
                status = "GAMEOVER"

        if status != "MENU_AWAL" and status != "MENU_WAKTU":
            screen.fill((0, 0, 0))
            gambar_papan(screen, board, selected_sq, legal_moves, mode_lawan)
            gambar_info(screen, board, w_p, w_h)
            if status == "GAMEOVER":
                overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA); overlay.fill((0, 0, 0, 180)); screen.blit(overlay, (0, 0))
                box = pygame.Rect(WIDTH // 2 - 175, HEIGHT // 2 - 150, 350, 300); pygame.draw.rect(screen, (255, 255, 255), box, border_radius=15)
                t1, t2 = FONT_WIN.render("GAME OVER", True, (0, 0, 0)), FONT_INFO.render(hasil, True, (200, 0, 0))
                screen.blit(t1, t1.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 80))); screen.blit(t2, t2.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 30)))
                pygame.draw.rect(screen, (129, 182, 76), btn_menu_rect, border_radius=10); pygame.draw.rect(screen, (200, 50, 50), btn_exit_rect, border_radius=10)
                r1, r2 = FONT_INFO.render("MENU UTAMA", True, (255, 255, 255)), FONT_INFO.render("KELUAR", True, (255, 255, 255))
                screen.blit(r1, r1.get_rect(center=btn_menu_rect.center)); screen.blit(r2, r2.get_rect(center=btn_exit_rect.center))
        pygame.display.flip()

if __name__ == "__main__":
    main()