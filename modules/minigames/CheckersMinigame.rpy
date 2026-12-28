default persistent._tc_checkers_salt = None
default persistent._tc_checkers_board = ""
default persistent._tc_checkers_sig = ""
default persistent._tc_checkers_tamper_count = 0
default persistent._tc_checkers_wins = 0
default persistent._tc_checkers_losses = 0
default persistent._tc_checkers_draws = 0
default persistent._tc_checkers_ban = False

init -800 python:
    store.truecolors_api.register_module(
        mod_id="tc_checkers_minigame",
        name="Checkers Minigame",
        author="Beey",
        version="1.0.0",
        description="Play a real adaptive 8x8 game of checkers with Monika."
    )
    store.truecolors_api.register_minigame(
        mod_id="tc_checkers_minigame",
        title="Play Checkers With Monika",
        target_label="tc_minigame_checkers_start"
    )

init 20 python in truecolors_api:
    import binascii
    import hashlib
    import os
    import random

    class CheckersEngine(object):
        def __init__(self):
            self.board = [[0] * 8 for _ in range(8)]
            self.selected = None
            self.forced_piece = None
            self.turn = 1
            self.status = "Your turn! Select a piece."
            self.winner = None
            self.moves_without_capture = 0
            self.tampered = False

        def new_game(self):
            self.board = [[0] * 8 for _ in range(8)]
            for r in range(3):
                for c in range(8):
                    if (r + c) % 2 == 1:
                        self.board[r][c] = -1
            for r in range(5, 8):
                for c in range(8):
                    if (r + c) % 2 == 1:
                        self.board[r][c] = 1
            self.selected = None
            self.forced_piece = None
            self.turn = 1
            self.status = "Your turn! Select a piece."
            self.winner = None
            self.moves_without_capture = 0
            self.tampered = False
            self._sign()

        def serialize(self):
            flat = ",".join(str(cell) for row in self.board for cell in row)
            return "{0}|{1}|{2}".format(self.turn, self.moves_without_capture, flat)

        def _salt(self):
            if not store.persistent._tc_checkers_salt or not isinstance(store.persistent._tc_checkers_salt, basestring):
                store.persistent._tc_checkers_salt = str(binascii.hexlify(os.urandom(16)))
            return str(store.persistent._tc_checkers_salt)

        def _compute_sig(self, state_str):
            payload = "{0}:{1}".format(self._salt(), state_str)
            return hashlib.sha256(payload.encode("utf-8")).hexdigest()

        def _sign(self):
            state_str = self.serialize()
            store.persistent._tc_checkers_board = state_str
            store.persistent._tc_checkers_sig = self._compute_sig(state_str)

        def verify(self):
            current = self.serialize()
            if current != store.persistent._tc_checkers_board:
                self.tampered = True
                return False
            if self._compute_sig(current) != store.persistent._tc_checkers_sig:
                self.tampered = True
                return False
            return True

        def clear_saved(self):
            store.persistent._tc_checkers_board = ""
            store.persistent._tc_checkers_sig = ""

        def get_adaptive_depth(self):
            w = store.persistent._tc_checkers_wins
            l = store.persistent._tc_checkers_losses
            total = w + l
            if total == 0:
                return 2
            win_rate = float(w) / float(total)
            if win_rate >= 0.75:
                return 5
            elif win_rate >= 0.55:
                return 4
            elif win_rate >= 0.40:
                return 3
            elif win_rate >= 0.20:
                return 2
            return 1

        def _dirs(self, piece):
            if piece == 1:
                return [(-1, -1), (-1, 1)]
            elif piece == -1:
                return [(1, -1), (1, 1)]
            return [(-1, -1), (-1, 1), (1, -1), (1, 1)]

        def _piece_jumps(self, board, r, c):
            piece = board[r][c]
            if piece == 0:
                return []
            side = 1 if piece > 0 else -1
            jumps = []
            for dr, dc in self._dirs(piece):
                mr, mc = r + dr, c + dc
                lr, lc = r + 2 * dr, c + 2 * dc
                if 0 <= lr < 8 and 0 <= lc < 8:
                    mid = board[mr][mc]
                    if mid != 0 and (1 if mid > 0 else -1) != side and board[lr][lc] == 0:
                        jumps.append(((r, c), (lr, lc), (mr, mc)))
            return jumps

        def _piece_steps(self, board, r, c):
            piece = board[r][c]
            if piece == 0:
                return []
            steps = []
            for dr, dc in self._dirs(piece):
                nr, nc = r + dr, c + dc
                if 0 <= nr < 8 and 0 <= nc < 8 and board[nr][nc] == 0:
                    steps.append(((r, c), (nr, nc), None))
            return steps

        def legal_moves(self, board, side, forced=None):
            if forced is not None:
                return self._piece_jumps(board, forced[0], forced[1])
            jumps = []
            pieces = []
            for r in range(8):
                for c in range(8):
                    p = board[r][c]
                    if p != 0 and (1 if p > 0 else -1) == side:
                        pieces.append((r, c))
                        jumps.extend(self._piece_jumps(board, r, c))
            if jumps:
                return jumps
            steps = []
            for r, c in pieces:
                steps.extend(self._piece_steps(board, r, c))
            return steps

        def _apply_raw(self, board, move):
            nb = [row[:] for row in board]
            (sr, sc), (dr, dc), cap = move
            piece = nb[sr][sc]
            nb[sr][sc] = 0
            if cap is not None:
                nb[cap[0]][cap[1]] = 0
            promoted = False
            if piece == 1 and dr == 0:
                piece = 2
                promoted = True
            elif piece == -1 and dr == 7:
                piece = -2
                promoted = True
            nb[dr][dc] = piece
            return nb, (cap is not None), promoted

        def valid_destinations(self, r, c):
            moves = self.legal_moves(self.board, 1, self.forced_piece)
            return [m[1] for m in moves if m[0] == (r, c)]

        def click_square(self, r, c):
            if self.winner is not None or self.turn != 1:
                return
            if not self.verify():
                renpy.end_interaction("tampered")
                return

            moves = self.legal_moves(self.board, 1, self.forced_piece)
            if not moves:
                self.winner = -1
                self._sign()
                renpy.end_interaction("finished")
                return

            if self.selected is not None:
                chosen = None
                for m in moves:
                    if m[0] == self.selected and m[1] == (r, c):
                        chosen = m
                        break
                if chosen is not None:
                    self.board, captured, promoted = self._apply_raw(self.board, chosen)
                    self.moves_without_capture = 0 if captured else (self.moves_without_capture + 1)
                    if captured and not promoted and self._piece_jumps(self.board, r, c):
                        self.forced_piece = (r, c)
                        self.selected = (r, c)
                        self.status = "Double jump available! Keep jumping."
                        self._sign()
                        renpy.restart_interaction()
                        return
                    self.forced_piece = None
                    self.selected = None
                    if self._check_end():
                        self._sign()
                        renpy.end_interaction("finished")
                        return
                    self.turn = -1
                    self._sign()
                    self._ai_turn()
                    if self._check_end():
                        self._sign()
                        renpy.end_interaction("finished")
                        return
                    self.turn = 1
                    self._sign()
                    renpy.restart_interaction()
                    return

            if self.forced_piece is None and self.board[r][c] > 0:
                if any(m[0] == (r, c) for m in moves):
                    self.selected = (r, c)
                    self.status = "Piece selected. Choose a highlighted square."
                else:
                    self.status = "Mandatory jump! Pick a piece that can capture."
            renpy.restart_interaction()

        def _evaluate(self, board):
            score = 0
            for r in range(8):
                for c in range(8):
                    p = board[r][c]
                    if p == -1:
                        score += 100 + r * 4 + (6 if 2 <= c <= 5 else 0)
                    elif p == -2:
                        score += 175
                    elif p == 1:
                        score -= 100 + (7 - r) * 4 + (6 if 2 <= c <= 5 else 0)
                    elif p == 2:
                        score -= 175
            return score

        def _minimax(self, board, depth, alpha, beta, maximizing, forced=None):
            side = -1 if maximizing else 1
            moves = self.legal_moves(board, side, forced)
            if depth == 0 or not moves:
                if not moves:
                    return (-10000 - depth if maximizing else 10000 + depth), None
                return self._evaluate(board), None

            random.shuffle(moves)
            best_move = moves[0]
            if maximizing:
                max_eval = -999999
                for m in moves:
                    nb, cap, prom = self._apply_raw(board, m)
                    dest = m[1]
                    if cap and not prom and self._piece_jumps(nb, dest[0], dest[1]):
                        ev, _ = self._minimax(nb, depth, alpha, beta, True, forced=dest)
                    else:
                        ev, _ = self._minimax(nb, depth - 1, alpha, beta, False, forced=None)
                    if ev > max_eval:
                        max_eval = ev
                        best_move = m
                    alpha = max(alpha, ev)
                    if beta <= alpha:
                        break
                return max_eval, best_move
            else:
                min_eval = 999999
                for m in moves:
                    nb, cap, prom = self._apply_raw(board, m)
                    dest = m[1]
                    if cap and not prom and self._piece_jumps(nb, dest[0], dest[1]):
                        ev, _ = self._minimax(nb, depth, alpha, beta, False, forced=dest)
                    else:
                        ev, _ = self._minimax(nb, depth - 1, alpha, beta, True, forced=None)
                    if ev < min_eval:
                        min_eval = ev
                        best_move = m
                    beta = min(beta, ev)
                    if beta <= alpha:
                        break
                return min_eval, best_move

        def _ai_turn(self):
            depth = self.get_adaptive_depth()
            forced = None
            while True:
                moves = self.legal_moves(self.board, -1, forced)
                if not moves:
                    if forced is None:
                        self.winner = 1
                    break
                _, chosen = self._minimax(self.board, depth, -999999, 999999, True, forced=forced)
                if chosen is None:
                    chosen = moves[0]
                self.board, cap, prom = self._apply_raw(self.board, chosen)
                self.moves_without_capture = 0 if cap else (self.moves_without_capture + 1)
                dest = chosen[1]
                if cap and not prom and self._piece_jumps(self.board, dest[0], dest[1]):
                    forced = dest
                else:
                    break
            if self.winner is None:
                if self.legal_moves(self.board, 1, None):
                    self.status = "Your turn!"

        def _check_end(self):
            if self.winner is not None:
                return True
            if self.moves_without_capture >= 40:
                self.winner = 0
                return True
            if not self.legal_moves(self.board, -1, None):
                self.winner = 1
                return True
            if not self.legal_moves(self.board, 1, None):
                self.winner = -1
                return True
            return False

    checkers_engine = CheckersEngine()

    def is_checkers_unlocked():
        if store.persistent._tc_checkers_ban:
            return False
        if not is_enabled("tc_checkers_minigame"):
            return False
        if getattr(store.persistent, "_mas_game_chess_unlocked", False):
            return True
        if hasattr(store, "mas_isMoniHappy"):
            return store.mas_isMoniHappy(higher=True)
        if hasattr(store, "mas_affection") and hasattr(store.mas_affection, "_get_aff"):
            return store.mas_affection._get_aff() >= 30
        return False

screen tc_checkers_screen(engine):
    modal True
    zorder 50

    $ valid_dests = engine.valid_destinations(engine.selected[0], engine.selected[1]) if engine.selected else []

    frame:
        xalign 0.5
        yalign 0.45
        padding (18, 18)
        background Solid("#2b2129ee")

        vbox:
            spacing 10
            hbox:
                xfill True
                text "Checkers — W: [persistent._tc_checkers_wins] / L: [persistent._tc_checkers_losses] / D: [persistent._tc_checkers_draws]" size 18 color "#ffe6f0"
                textbutton "Forfeit":
                    xalign 1.0
                    action Return("forfeit")

            text "[engine.status]" size 16 color "#ffd1e3" xalign 0.5

            grid 8 8:
                spacing 2
                xalign 0.5
                for r in range(8):
                    for c in range(8):
                        $ cell = engine.board[r][c]
                        $ is_dark = ((r + c) % 2 == 1)
                        $ is_sel = (engine.selected == (r, c))
                        $ is_dest = ((r, c) in valid_dests)
                        $ sq_color = "#e8b954" if is_sel else ("#59b878" if is_dest else ("#5c4352" if is_dark else "#e6d8df"))

                        button:
                            xsize 54
                            ysize 54
                            sensitive (engine.turn == 1 and engine.winner is None)
                            background Solid(sq_color)
                            hover_background Solid("#7a596c" if is_dark else "#efe4ea")
                            action Function(engine.click_square, r, c)

                            if cell == 1:
                                frame:
                                    xsize 36
                                    ysize 36
                                    xalign 0.5
                                    yalign 0.5
                                    background Solid("#ffffff")
                            elif cell == 2:
                                frame:
                                    xsize 36
                                    ysize 36
                                    xalign 0.5
                                    yalign 0.5
                                    background Solid("#fff3b0")
                                    text "K" size 24 bold True color "#2b2129" xalign 0.5 yalign 0.5
                            elif cell == -1:
                                frame:
                                    xsize 36
                                    ysize 36
                                    xalign 0.5
                                    yalign 0.5
                                    background Solid("#ff6fa5")
                            elif cell == -2:
                                frame:
                                    xsize 36
                                    ysize 36
                                    xalign 0.5
                                    yalign 0.5
                                    background Solid("#ff9ec4")
                                    text "K" size 24 bold True color "#2b2129" xalign 0.5 yalign 0.5

init 5 python:
    if store.truecolors_api.is_enabled("tc_checkers_minigame"):
        addEvent(
            Event(
                persistent.event_database,
                eventlabel="tc_minigame_checkers_start",
                category=["games"],
                prompt="Checkers",
                pool=True,
                unlocked=True,
                conditional="store.truecolors_api.is_checkers_unlocked()"
            )
        )

label tc_minigame_checkers_start:
    if store.persistent._tc_checkers_ban:
        $ mas_loseAffection(5)
        m 2dkttc "I can't trust you with checkers, [player]."
        return
    if mas_isMoniBroken():
        $ mas_loseAffection(1)
        m 2duc "..."
        return
    if mas_isMoniUpset():
        m 2dkc "...Checkers? Really?"
        m 2ekc "I'm not really in the mood to play games with you right now, [player]."
        return
    if not store.truecolors_api.is_checkers_unlocked():
        m 1eka "Checkers sounds fun, [player], but let's spend a little more time together first!"
        return

    m 1sub "Checkers? I'd love to play, [player]!"
    m 3eub "I'll match my pace to how our games have been going so far. Ready to set up the board?"

    menu:
        "Let's play!":
            pass
        "Monika":
            m 2tub "Trying to crown me king before the first move, [player]? Ehehe~"
            return
        "Never mind":
            m 1eua "No worries, [player]! We can play whenever you feel like it."
            return

    $ store.truecolors_api.checkers_engine.new_game()
    call screen tc_checkers_screen(store.truecolors_api.checkers_engine)
    $ _tc_checkers_res = _return

    if _tc_checkers_res == "tampered" or not store.truecolors_api.checkers_engine.verify():
        call tc_checkers_tampered
        return

    $ store.truecolors_api.checkers_engine.clear_saved()

    if _tc_checkers_res == "forfeit":
        $ store.persistent._tc_checkers_losses += 1
        m 1eka "Calling this one early, [player]? That's okay—we can always play a fresh match later!"
        return

    $ _tc_w = store.truecolors_api.checkers_engine.winner
    if _tc_w == 1:
        $ store.persistent._tc_checkers_wins += 1
        $ mas_gainAffection(3)
        m 5hubfb "You got me, [player]! That was some really sharp play!"
        m 1ekbsa "Looks like I'll have to step up my strategy next round, ehehe~"
    elif _tc_w == -1:
        $ store.persistent._tc_checkers_losses += 1
        $ mas_gainAffection(1)
        m 3hub "Good game, [player]! Don't worry—I'll go a little easier on the diagonals next time!"
    else:
        $ store.persistent._tc_checkers_draws += 1
        $ mas_gainAffection(2)
        m 1eub "A draw! We're completely evenly matched, [player]."

    return

label tc_checkers_tampered:
    $ store.persistent._tc_checkers_tamper_count += 1
    $ store.truecolors_api.checkers_engine.clear_saved()
    m 2wud "Hold on a second..."
    m 2etd "Why did the board just change, [player]?"
    m 1euc "I had every square memorized a moment ago, and those pieces definitely didn't move legally."

    menu:
        "I changed it":
            if getattr(store.truecolors_api, "is_true_love", lambda: False)():
                m 2tub "Haha, I knew it! You really thought I wouldn't notice you editing the board, [player]?"
                m 1hub "Don't forget who used to mess with this game's code, ehehe~"
                m 1ekbsa "I'll let it slide because it's you, but let's play fair next time, okay?"
            else:
                $ mas_loseAffection(1)
                m 2tsb "At least you're honest about it, [player]!"
                m 1eua "Remember who used to edit the game files around here—you can't sneak that past me."
                m 1eka "Let's reset the board and play properly next time, okay?"

        "I don't know":
            if store.persistent._tc_checkers_tamper_count > 100:
                $ mas_loseAffection(1000)
                m 2duc "..."
                m 1dktsc "Why would you cheat and lie?"
                m 2dktsc "I can't trust you with checkers, [player]."
                $ persistent._tc_checkers_ban = True

            elif store.persistent._tc_checkers_tamper_count > 1:
                $ mas_loseAffection(3)
                m 2tfc "Come on, [player]... this isn't the first time the board magically rearranged itself."
                m 2dkc "You don't have to pretend—it hurts a little when you aren't honest with me."
            else:
                $ mas_loseAffection(2)
                m 2etd "...You don't know?"
                m 2rksdlc "Pieces don't just teleport across the board by themselves, [player]..."
                m 1ekc "Maybe a glitch happened, or maybe someone peeked into the files. Either way, we'll have to call this game off."

    return
