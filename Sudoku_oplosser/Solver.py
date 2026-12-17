import random
import copy


# Geef alle vakjes van een 3x3 blok terug
def get_block_cells(block_number):

    cells = []

    block_row = (block_number // 3) * 3
    block_col = (block_number % 3) * 3

    for row in range(block_row, block_row + 3):
        for col in range(block_col, block_col + 3):
            cells.append((row, col))

    return cells


# Vul de lege vakjes willekeurig in
def initialize_board(board):

    board = copy.deepcopy(board)

    fixed = []

    # Bepaal welke cijfers vaststaan
    for row in range(9):

        fixed_row = []

        for col in range(9):
            fixed_row.append(board[row][col] != 0)

        fixed.append(fixed_row)

    # Vul alle negen blokken in
    for block_number in range(9):

        cells = get_block_cells(block_number)

        missing = list(range(1, 10))

        # Verwijder de cijfers die al aanwezig zijn
        for row, col in cells:

            if fixed[row][col]:
                missing.remove(board[row][col])

        random.shuffle(missing)

        # Vul de lege vakjes
        for row, col in cells:

            if not fixed[row][col]:
                board[row][col] = missing.pop()

    return board, fixed


# Bereken de score van de sudoku
def evaluate(board):

    score = 0

    # Tel de ontbrekende cijfers per rij
    for row in board:
        score += 9 - len(set(row))

    # Tel de ontbrekende cijfers per kolom
    for col in range(9):

        column = []

        for row in range(9):
            column.append(board[row][col])

        score += 9 - len(set(column))

    return score


# Geef alle mogelijke swaps binnen een blok
def get_swaps(board, fixed, block_number):

    cells = get_block_cells(block_number)

    free_cells = []

    # Zoek de vakjes die veranderd mogen worden
    for row, col in cells:

        if not fixed[row][col]:
            free_cells.append((row, col))

    swaps = []

    # Maak alle mogelijke combinaties
    for i in range(len(free_cells)):
        for j in range(i + 1, len(free_cells)):
            swaps.append((free_cells[i], free_cells[j]))

    return swaps


# Hill Climbing algoritme
def hill_climbing(board, fixed, evaluate,
                  plateau_limit=100,
                  max_iterations=10000,
                  on_step=None):

    current_score = evaluate(board)

    plateau_steps = 0
    iterations = 0

    while current_score > 0:

        # Stop als het algoritme te lang vastzit
        if plateau_steps >= plateau_limit:
            break

        if iterations >= max_iterations:
            break

        # Kies een willekeurig blok
        block_number = random.randint(0, 8)

        swaps = get_swaps(board, fixed, block_number)

        best_score = current_score
        best_swap = None

        # Probeer alle mogelijke swaps
        for (r1, c1), (r2, c2) in swaps:

            # Verwissel twee cijfers tijdelijk
            board[r1][c1], board[r2][c2] = (
                board[r2][c2], board[r1][c1]
            )

            new_score = evaluate(board)

            # Bewaar een betere swap
            if new_score < best_score:

                best_score = new_score
                best_swap = (r1, c1, r2, c2)

            # Een gelijke score is ook toegestaan
            elif new_score == best_score:

                if best_swap is None or random.choice([True, False]):
                    best_swap = (r1, c1, r2, c2)

            # Draai de tijdelijke swap terug
            board[r1][c1], board[r2][c2] = (
                board[r2][c2], board[r1][c1]
            )

        # Voer de beste swap definitief uit
        if best_swap is not None:

            r1, c1, r2, c2 = best_swap

            board[r1][c1], board[r2][c2] = (
                board[r2][c2], board[r1][c1]
            )

            # Controleer of de score verbeterd is
            if best_score < current_score:
                plateau_steps = 0
            else:
                plateau_steps += 1

            current_score = best_score

            # Werk het grafische scherm bij
            if on_step is not None:
                on_step(board, "Hill Climbing")

        else:
            plateau_steps += 1

        iterations += 1

    return board, current_score


# Random Walk algoritme
def random_walk(board, fixed, S, on_step=None):

    for i in range(S):

        possible_blocks = []

        # Zoek blokken waarin swaps mogelijk zijn
        for block_number in range(9):

            swaps = get_swaps(board, fixed, block_number)

            if len(swaps) > 0:
                possible_blocks.append(block_number)

        if len(possible_blocks) == 0:
            break

        # Kies een willekeurig blok
        block_number = random.choice(possible_blocks)

        swaps = get_swaps(board, fixed, block_number)

        # Kies een willekeurige swap
        (r1, c1), (r2, c2) = random.choice(swaps)

        # Verwissel de cijfers
        board[r1][c1], board[r2][c2] = (
            board[r2][c2], board[r1][c1]
        )

        # Werk het grafische scherm bij
        if on_step is not None:
            on_step(board, "Random Walk")

    return board


# Iterated Local Search algoritme
def iterated_local_search(board, fixed, evaluate,
                          S=10,
                          max_restarts=100,
                          plateau_limit=100,
                          on_step=None):

    # Maak een kopie van het originele bord
    current_board = copy.deepcopy(board)

    # Begin met Hill Climbing
    current_board, current_score = hill_climbing(
        current_board,
        fixed,
        evaluate,
        plateau_limit,
        on_step=on_step
    )

    # Bewaar de beste oplossing
    best_board = copy.deepcopy(current_board)
    best_score = current_score

    restarts = 0

    while best_score > 0 and restarts < max_restarts:

        new_board = copy.deepcopy(current_board)

        # Voer Random Walk uit
        new_board = random_walk(new_board, fixed, S, on_step)

        # Voer opnieuw Hill Climbing uit
        new_board, new_score = hill_climbing(new_board, fixed, evaluate, plateau_limit, on_step=on_step)

        # Bewaar de oplossing als deze beter is
        if new_score < best_score:

            best_score = new_score
            best_board = copy.deepcopy(new_board)

        # Zoek verder vanuit de nieuwe toestand
        current_board = copy.deepcopy(new_board)
        current_score = new_score

        restarts += 1

    return best_board, best_score