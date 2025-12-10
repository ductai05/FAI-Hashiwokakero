from modules.cnf_generator import HashiCNF

class BaseSolver:
    def __init__(self, grid):
        self.rows = len(grid)
        self.cols = len(grid[0])
        self.cnf_gen = HashiCNF(grid)
        self.clauses = []
        self.var_map = {}
        self.potential_edges = []
        self.islands = []
        self.num_vars = 0

    def _init_cnf(self):
        self.clauses, self.var_map, self.potential_edges, self.islands = self.cnf_gen.generate_clauses()
        self.num_vars = len(self.var_map)
        print("var_map:", self.var_map)

    def solve(self):
        """
        Solves the puzzle.
        Returns:
            model (list): List of true literals (integer) if solution found, else None
        """
        raise NotImplementedError("Subclasses must implement solve()")

    def _bfs_check_connectivity(self, adj):
        """
        Check if the graph is connected using BFS.
        Returns: True if connected, False otherwise.
        """
        if len(self.islands) == 0:
            return True

        visited = set()
        queue = [0]
        visited.add(0)

        while queue:
            curr = queue.pop(0)
            for nxt in adj[curr]:
                if nxt not in visited:
                    visited.add(nxt)
                    queue.append(nxt)

        return len(visited) == len(self.islands)

