import sys
import itertools
from modules.solvers.base_solver import BaseSolver

sys.setrecursionlimit(5000)

class BruteForceSolver(BaseSolver):
    def __init__(self, grid):
        super().__init__(grid)

    def solve(self):
        self._init_cnf()

        for assignment in itertools.product([False, True], repeat=self.num_vars):   # var_id -> True/False
            model = self._assignment_to_model(assignment)

            if self._check_all_clauses(model):
                if self._check_connectivity(model):
                    return model
        return None

    def _assignment_to_model(self, assignment):
        """
        Convert assignment tuple Boolean to model (list of literals).

        assignment[i] = True  → literal (i+1) in model
        assignment[i] = False → literal -(i+1) in model
        """
        model = []
        for i, val in enumerate(assignment):
            var_id = i + 1
            if val:
                model.append(var_id)
            else:
                model.append(-var_id)
        return model

    def _check_all_clauses(self, model):
        model_set = set(model)

        for clause in self.clauses:
            satisfied = False
            for literal in clause:
                if literal in model_set:
                    satisfied = True
                    break

            if not satisfied:
                return False

        return True

    def _check_connectivity(self, model):
        model_set = set(model)

        adj = {i: [] for i in range(len(self.islands))}
        for e in self.potential_edges:
            if self.var_map[(e['idx'], 1)] in model_set:
                adj[e['u']].append(e['v'])
                adj[e['v']].append(e['u'])

        return self._bfs_check_connectivity(adj)
