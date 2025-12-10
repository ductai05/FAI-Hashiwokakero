import sys
from modules.solvers.base_solver import BaseSolver

sys.setrecursionlimit(5000)

class BacktrackingSolver(BaseSolver):
    def __init__(self, grid):
        super().__init__(grid)
        self.assignment = {}  # var_id -> True/False/None

    def solve(self):
        self._init_cnf()

        # Generate variable list and assignment dict
        self.variables = list(range(1, self.num_vars + 1))
        for var in self.variables:
            self.assignment[var] = None

        if self._backtrack(0):
            return self._assignment_to_model(self.assignment)

        return None

    def _backtrack(self, var_idx):
        result = self._check_all_clauses()
        if result == False:
            return False

        if var_idx == len(self.variables):
            return self._check_connectivity()

        var = self.variables[var_idx]

        # True
        self.assignment[var] = True
        if self._backtrack(var_idx + 1):
            return True

        # False
        self.assignment[var] = False
        if self._backtrack(var_idx + 1):
            return True

        # Backtrack
        self.assignment[var] = None
        return False

    def _check_clause(self, clause):
        """
        Check a CNF clause with the current assignment.
        Returns:
            True if satisfied,
            False if conflicted,
            None if undetermined (some vars unassigned)
        """
        has_unassigned = False

        for literal in clause:
            var = abs(literal)
            val = self.assignment.get(var)

            if val is None:
                has_unassigned = True
            elif literal > 0 and val == True:
                return True
            elif literal < 0 and val == False:
                return True

        if has_unassigned:
            return None
        return False

    def _check_all_clauses(self):
        """
        Check all CNF clauses with the current assignment.
        Returns:
            True: All satisfied
            False: Conflict exists
            None: Some clauses undetermined but no conflict
        """
        has_unassigned = False

        for clause in self.clauses:
            result = self._check_clause(clause)
            if result == False:
                return False
            if result is None:
                has_unassigned = True

        if has_unassigned:
            return None
        return True

    def _check_connectivity(self):
        adj = {i: [] for i in range(len(self.islands))}

        for e in self.potential_edges:
            var_1 = self.var_map[(e['idx'], 1)]
            if self.assignment.get(var_1):
                adj[e['u']].append(e['v'])
                adj[e['v']].append(e['u'])

        return self._bfs_check_connectivity(adj)

    def _assignment_to_model(self, assignment):
        """
        Convert assignment dict to model (list of literals).

        assignment[var_id] = True  → literal +var_id in model
        assignment[var_id] = False → literal -var_id in model
        """
        model = []
        for var_id in self.variables:
            val = assignment.get(var_id)
            if val:
                model.append(var_id)
            else:
                model.append(-var_id)
        return model

