import itertools
import random


class Minesweeper():
    """
    Minesweeper game representation
    """

    def __init__(self, height=8, width=8, mines=8):

        # Set initial width, height, and number of mines
        self.height = height
        self.width = width
        self.mines = set()

        # Initialize an empty field with no mines
        self.board = []
        for i in range(self.height):
            row = []
            for j in range(self.width):
                row.append(False)
            self.board.append(row)

        # Add mines randomly
        while len(self.mines) != mines:
            i = random.randrange(height)
            j = random.randrange(width)
            if not self.board[i][j]:
                self.mines.add((i, j))
                self.board[i][j] = True

        # At first, player has found no mines
        self.mines_found = set()

    def print(self):
        for i in range(self.height):
            print("--" * self.width + "-")
            for j in range(self.width):
                if self.board[i][j]:
                    print("|X", end="")
                else:
                    print("| ", end="")
            print("|")
        print("--" * self.width + "-")

    def is_mine(self, cell):
        i, j = cell
        return self.board[i][j]

    def nearby_mines(self, cell):
        count = 0
        for i in range(cell[0] - 1, cell[0] + 2):
            for j in range(cell[1] - 1, cell[1] + 2):
                if (i, j) == cell:
                    continue
                if 0 <= i < self.height and 0 <= j < self.width:
                    if self.board[i][j]:
                        count += 1
        return count

    def won(self):
        return self.mines_found == self.mines


class Sentence():
    """
    Logical statement about a Minesweeper game
    """

    def __init__(self, cells, count):
        self.cells = set(cells)
        self.count = count

    def __eq__(self, other):
        return self.cells == other.cells and self.count == other.count

    def __str__(self):
        return f"{self.cells} = {self.count}"

    def known_mines(self):
        # If count equals number of cells, all are mines
        if len(self.cells) == self.count:
            return set(self.cells)
        return set()

    def known_safes(self):
        # If count is 0, all cells are safe
        if self.count == 0:
            return set(self.cells)
        return set()

    def mark_mine(self, cell):
        # Remove mine from cells and decrease count
        if cell in self.cells:
            self.cells.remove(cell)
            self.count -= 1

    def mark_safe(self, cell):
        # Remove safe cell from cells, count unchanged
        if cell in self.cells:
            self.cells.remove(cell)


class MinesweeperAI():
    """
    Minesweeper game player
    """

    def __init__(self, height=8, width=8):
        self.height = height
        self.width = width
        self.moves_made = set()
        self.mines = set()
        self.safes = set()
        self.knowledge = []

    def mark_mine(self, cell):
        self.mines.add(cell)
        for sentence in self.knowledge:
            sentence.mark_mine(cell)

    def mark_safe(self, cell):
        self.safes.add(cell)
        for sentence in self.knowledge:
            sentence.mark_safe(cell)

    def add_knowledge(self, cell, count):
        # 1) Mark cell as a move made
        self.moves_made.add(cell)

        # 2) Mark cell as safe
        self.mark_safe(cell)

        # 3) Add new sentence based on neighbors
        neighbors = set()
        for i in range(cell[0] - 1, cell[0] + 2):
            for j in range(cell[1] - 1, cell[1] + 2):
                if (i, j) == cell:
                    continue
                if 0 <= i < self.height and 0 <= j < self.width:
                    if (i, j) in self.mines:
                        count -= 1  # Already know it's a mine
                    elif (i, j) not in self.safes:
                        neighbors.add((i, j))
        self.knowledge.append(Sentence(neighbors, count))

        # 4) Mark any cells as safe or mines if possible
        changed = True
        while changed:
            changed = False
            for sentence in self.knowledge.copy():
                mines = sentence.known_mines()
                safes = sentence.known_safes()
                if mines:
                    for mine in mines.copy():
                        self.mark_mine(mine)
                    changed = True
                if safes:
                    for safe in safes.copy():
                        self.mark_safe(safe)
                    changed = True

        # 5) Infer new sentences using subset method
        new_sentences = []
        for s1 in self.knowledge:
            for s2 in self.knowledge:
                if s1 == s2:
                    continue
                if s1.cells and s2.cells and s1.cells.issubset(s2.cells):
                    new_cells = s2.cells - s1.cells
                    new_count = s2.count - s1.count
                    new_sentence = Sentence(new_cells, new_count)
                    if new_sentence not in self.knowledge:
                        new_sentences.append(new_sentence)
        self.knowledge.extend(new_sentences)

        # Clean up empty sentences
        self.knowledge = [s for s in self.knowledge if len(s.cells) > 0]

    def make_safe_move(self):
        for cell in self.safes:
            if cell not in self.moves_made:
                return cell
        return None

    def make_random_move(self):
        all_cells = [
            (i, j)
            for i in range(self.height)
            for j in range(self.width)
            if (i, j) not in self.moves_made
            and (i, j) not in self.mines
        ]
        if all_cells:
            return random.choice(all_cells)
        return None