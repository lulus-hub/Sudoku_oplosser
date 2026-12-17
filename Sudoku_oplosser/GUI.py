import tkinter as tk
from pathlib import Path
from Solver import initialize_board
from Solver import evaluate
from Solver import iterated_local_search


# Maak het grafische venster
root = tk.Tk()
root.title("Sudoku oplosser")
root.resizable(False, False)


# Maak de titel
tk.Label(
    root,
    text="Sudoku oplosser",
    font=("Arial", 24)
).pack(pady=10)


# Lees de sudoku puzzels uit het tekstbestand
def read_puzzles():

    path = Path(__file__).parent / "Sudoku_puzzels_2627.txt"

    puzzles = []

    with open(path, "r") as file:

        for line in file:

            # Sla titels en lege regels over
            if line.startswith("Grid") or line.strip() == "":
                continue

            numbers = list(map(int, line.split()))

            board = []

            # Verdeel de cijfers over 9 rijen
            for i in range(0, 81, 9):
                board.append(numbers[i:i + 9])

            puzzles.append(board)

    return puzzles


# Lees alle puzzels in
puzzles = read_puzzles()


# Teken het sudoku bord
def draw_board(board, fixed=None):

    canvas.delete("all")

    # Teken de cijfers
    for row in range(9):
        for col in range(9):

            number = board[row][col]

            x = col * 40 + 22
            y = row * 40 + 22

            color = "black"

            # Geef veranderbare cijfers een blauwe kleur
            if fixed is not None:
                if not fixed[row][col]:
                    color = "blue"

            if number != 0:

                canvas.create_text(
                    x, y,
                    text=str(number),
                    font=("Arial", 20),
                    fill=color
                )

    # Teken de lijnen
    for i in range(10):

        if i % 3 == 0:
            width = 3
        else:
            width = 1

        position = i * 40 + 2

        # Verticale lijnen
        canvas.create_line(position, 2, position, 362,width=width)

        # Horizontale lijnen
        canvas.create_line(2, position, 362, position, width=width)


# Laat de gekozen puzzel zien
def select_puzzle(selected):

    index = int(selected) - 1

    draw_board(puzzles[index])

    score_label.config(text="Score: -")
    status_label.config(text="Klaar om te starten")


# Start het algoritme
def start_solver():

    # Bepaal welke puzzel is gekozen
    index = int(choice.get()) - 1

    # Lees de waarde van S
    try:
        S = int(s_value.get())

        if S < 0:
            raise ValueError

    except ValueError:
        status_label.config(text="Ongeldige waarde voor S")
        return

    # Vul alle lege vakjes willekeurig in
    board, fixed = initialize_board(puzzles[index])

    # Teken het ingevulde bord
    draw_board(board, fixed)

    # Laat de beginscore zien
    score_label.config(
        text="Score: " + str(evaluate(board))
    )

    # Blokkeer de knoppen tijdens het zoeken
    start_button.config(state="disabled")
    puzzle_menu.config(state="disabled")
    s_entry.config(state="disabled")

    # Werk het scherm bij na iedere swap
    def update_screen(board, phase):

        draw_board(board, fixed)

        score = evaluate(board)

        score_label.config(text="Score: " + str(score))
        status_label.config(text=phase)

        root.update()

        # Vertraging zodat de swaps zichtbaar zijn
        root.after(10)

    # Start Iterated Local Search
    try:
        root.update()

        solution, score = iterated_local_search(
            board,
            fixed,
            evaluate,
            S=S,
            on_step=update_screen
        )

        # Teken de beste gevonden oplossing
        draw_board(solution, fixed)

        score_label.config(text="Score: " + str(score))

        if score == 0:
            status_label.config(text="Sudoku opgelost!")
        else:
            status_label.config(text="Geen volledige oplossing")

        # Maak de knoppen weer beschikbaar
        start_button.config(state="normal")
        puzzle_menu.config(state="normal")
        s_entry.config(state="normal")

    except tk.TclError:
        # Het venster is mogelijk gesloten
        return


# Maak het keuzemenu
tk.Label(root, text="Kies een puzzel").pack()

choice = tk.StringVar(value="1")

puzzle_menu = tk.OptionMenu(
    root,
    choice,
    "1", "2", "3", "4", "5",
    command=select_puzzle
)

puzzle_menu.pack(pady=5)


# Maak het sudoku tekengebied
canvas = tk.Canvas(root, width=364, height=364, bg="white", highlightthickness=0)

canvas.pack(padx=15, pady=10)


# Maak het invoerveld voor S
tk.Label(root, text="Random Walk (S)").pack()

s_value = tk.StringVar(value="10")

s_entry = tk.Entry(root, textvariable=s_value, width=10, justify="center")

s_entry.pack(pady=5)


# Maak het label voor de score
score_label = tk.Label(root, text="Score: -", font=("Arial", 18))

score_label.pack(pady=5)


# Maak het label voor de status
status_label = tk.Label(
    root,
    text="Klaar om te starten"
)

status_label.pack(pady=5)


# Maak de startknop
start_button = tk.Button(root, text="Start algoritme",command=start_solver)

start_button.pack(pady=10)


# Laat de eerste puzzel zien
draw_board(puzzles[0])


# Houd het venster open
root.mainloop()