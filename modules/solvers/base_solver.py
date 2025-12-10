class BaseSolver:
    def __init__(self, grid):
        self.grid = grid
        
    def solve(self):
        """
        Solves the puzzle.
        Returns:
            model (list): List of true literals (integer) if solution found, else None
        """
        raise NotImplementedError("Subclasses must implement solve()")
