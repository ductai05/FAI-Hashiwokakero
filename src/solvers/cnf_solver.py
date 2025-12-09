import os
import itertools
from pysat.solvers import Glucose3
import random 

class HashiGenerator:
    def __init__(self, width, height, num_islands):
        self.width = width
        self.height = height
        self.target_islands = num_islands
        self.grid = [[0 for _ in range(width)] for _ in range(height)]
        # used_cells stores coordinates that already have islands or bridges to avoid crossing
        self.used_cells = set() 
        self.islands = [] # Stores coordinates of created islands

    def _is_valid_pos(self, r, c):
        return 0 <= r < self.height and 0 <= c < self.width

    def _get_path_cells(self, r1, c1, r2, c2):
        """Get the list of cells between two points (excluding endpoints)"""
        cells = []
        if r1 == r2: # Horizontal
            c_min, c_max = min(c1, c2), max(c1, c2)
            for c in range(c_min + 1, c_max):
                cells.append((r1, c))
        else: # Vertical
            r_min, r_max = min(r1, r2), max(r1, r2)
            for r in range(r_min + 1, r_max):
                cells.append((r, c1))
        return cells

    def generate(self):
        # 1. Place the first island randomly
        start_r = random.randint(0, self.height - 1)
        start_c = random.randint(0, self.width - 1)
        self.grid[start_r][start_c] = 0 # Initial value is 0
        self.islands.append((start_r, start_c))
        self.used_cells.add((start_r, start_c))

        attempts = 0
        # 2. Loop to expand islands
        while len(self.islands) < self.target_islands and attempts < 1000:
            attempts += 1
            
            # Randomly select an existing island to expand from
            src_r, src_c = random.choice(self.islands)
            
            # Randomly choose direction and distance
            directions = [(0, 1), (0, -1), (1, 0), (-1, 0)] # Right, Left, Down, Up
            random.shuffle(directions)
            
            found_move = False
            for dr, dc in directions:
                # Random island distance from 2 to min(width, height)
                dist = random.randint(2, max(self.width, self.height) // 2)
                dst_r, dst_c = src_r + dr * dist, src_c + dc * dist
                
                # Check validity
                if not self._is_valid_pos(dst_r, dst_c):
                    continue
                
                # Check if destination is already an island
                # For simple maps, only connect to empty land (new island).
                # For more complex maps, can connect to old islands (merge). Here we prefer creating new islands.
                if (dst_r, dst_c) in self.used_cells:
                    continue

                # Check if the path crosses any existing island or bridge
                path = self._get_path_cells(src_r, src_c, dst_r, dst_c)
                if any(cell in self.used_cells for cell in path):
                    continue

                # --- IF VALID, CONNECT BRIDGE ---
                bridges = random.choice([1, 2]) # 1 or 2 bridges
                
                # Update island value (number of bridges connected to it)
                # Source island
                if self.grid[src_r][src_c] + bridges > 8: continue # Max 8 bridges
                self.grid[src_r][src_c] += bridges
                
                # Destination island (newly created)
                self.grid[dst_r][dst_c] = bridges 
                
                # Update state
                self.islands.append((dst_r, dst_c))
                self.used_cells.add((dst_r, dst_c))
                for cell in path:
                    self.used_cells.add(cell)
                
                found_move = True
                break
            
            if not found_move:
                # If this island is stuck and cannot expand, can optionally remove from islands list
                pass

        return self.grid

    def print_grid(self):
        print(f"--- Generated Map ({len(self.islands)} islands) ---")
        for row in self.grid:
            # Print numbers > 0, print 0 as dot for readability
            print("  ".join([str(x) if x > 0 else "." for x in row]))

    def save_to_file(self, filename):
        with open(filename, "w") as f:
            for row in self.grid:
                f.write(", ".join(map(str, row)) + "\n")
        print(f"Saved to {filename}")

def generate_sample_inputs():
    """
    Generate 10 sample input files:
    - 6 files with fixed sizes: 7x7, 9x9, 11x11, 13x13, 17x17, 20x20
    - 4 files with random sizes (width/height from 7 to 20)
    """
    import os
    input_dir = os.path.join(os.path.dirname(__file__), '../inputs')
    input_dir = os.path.abspath(input_dir)

    if not os.path.exists(input_dir):
        os.makedirs(input_dir)
        print(f"Created directory: {input_dir}")

    print("Generating 10 custom puzzles...")

    # Fixed sizes and reasonable island counts
    fixed_sizes = [
        (7, 7, random.randint(6, 8)),
        (9, 9, random.randint(8, 12)),
        (11, 11, random.randint(10, 15)),
        (13, 13, random.randint(13, 18)),
        (17, 17, random.randint(18, 25)),
        (20, 20, random.randint(22, 30)),
    ]
    # Generate 6 fixed size files
    for i, (w, h, num_islands) in enumerate(fixed_sizes, 1):
        gen = HashiGenerator(width=w, height=h, num_islands=num_islands)
        grid = gen.generate()
        filename = os.path.join(input_dir, f"input-{i:02d}.txt")
        try:
            with open(filename, "w") as f:
                for row in grid:
                    line = ", ".join(str(x) for x in row)
                    f.write(line + "\n")
            print(f"  [OK] Generated {filename} (Size: {w}x{h}, Islands: ~{len(gen.islands)})")
        except IOError as e:
            print(f"  [ERR] Could not write to {filename}: {e}")

    # Generate 4 random size files
    for i in range(7, 11):
        w = random.randint(7, 20)
        h = random.randint(7, 20)
        num_islands = random.randint(max(5, w//2), min(30, w*h//4))
        gen = HashiGenerator(width=w, height=h, num_islands=num_islands)
        grid = gen.generate()
        filename = os.path.join(input_dir, f"input-{i:02d}.txt")
        try:
            with open(filename, "w") as f:
                for row in grid:
                    line = ", ".join(str(x) for x in row)
                    f.write(line + "\n")
            print(f"  [OK] Generated {filename} (Size: {w}x{h}, Islands: ~{len(gen.islands)})")
        except IOError as e:
            print(f"  [ERR] Could not write to {filename}: {e}")

    print(f"\n>> Successfully created 10 input files in '{input_dir}'.")

class HashiSolver:
    def __init__(self, grid):
        self.grid = grid
        self.rows = len(grid)
        self.cols = len(grid[0])
        self.islands = []
        self.potential_edges = []
        self.var_map = {} 
        self.sat_solver = Glucose3()
        
        # Parse grid to find islands
        for r in range(self.rows):
            for c in range(self.cols):
                if grid[r][c] > 0:
                    self.islands.append({'r': r, 'c': c, 'val': grid[r][c], 'id': len(self.islands)})

    def solve_process(self):
        # 1. Define variables (potential edges)
        self._find_potential_edges()
        
        # 2. Create CNF constraints
        self._gen_consistency() # If there are 2 bridges -> there is 1 bridge
        self._gen_crossing()    # No crossing bridges
        self._gen_capacity()    # Satisfy island bridge count

        print("var_map:", self.var_map)
        
        # 3. Solve and check connectivity
        while self.sat_solver.solve():
            model = self.sat_solver.get_model()
            if self._check_connectivity(model):
                return model # Found valid solution
            else:
                # If not connected, block this solution and continue
                self._add_connectivity_constraint()
        
        return None # No solution

    def _find_potential_edges(self):
        n = len(self.islands)
        edges = []
        for i in range(n):
            for j in range(i + 1, n):
                u, v = self.islands[i], self.islands[j]
                edge_info = None
                
                # Horizontal
                if u['r'] == v['r']:
                    c_min, c_max = min(u['c'], v['c']), max(u['c'], v['c'])
                    if all(self.grid[u['r']][k] == 0 for k in range(c_min + 1, c_max)):
                        edge_info = {'type': 'h', 'r': u['r'], 'c_min': c_min, 'c_max': c_max}
                # Vertical
                elif u['c'] == v['c']:
                    r_min, r_max = min(u['r'], v['r']), max(u['r'], v['r'])
                    if all(self.grid[k][u['c']] == 0 for k in range(r_min + 1, r_max)):
                        edge_info = {'type': 'v', 'c': u['c'], 'r_min': r_min, 'r_max': r_max}
                
                if edge_info:
                    idx = len(edges)
                    self.var_map[(idx, 1)] = len(self.var_map) + 1
                    self.var_map[(idx, 2)] = len(self.var_map) + 1
                    edge_info.update({'u': i, 'v': j, 'idx': idx})
                    edges.append(edge_info)
        self.potential_edges = edges

    def _gen_consistency(self):
        for idx in range(len(self.potential_edges)):
            self.sat_solver.add_clause([-self.var_map[(idx, 2)], self.var_map[(idx, 1)]])

    def _gen_crossing(self):
        for i, e1 in enumerate(self.potential_edges):
            for j, e2 in enumerate(self.potential_edges):
                if i >= j: continue
                if e1['type'] == 'h' and e2['type'] == 'v':
                    if (e1['c_min'] < e2['c'] < e1['c_max']) and (e2['r_min'] < e1['r'] < e2['r_max']):
                        self.sat_solver.add_clause([-self.var_map[(i, 1)], -self.var_map[(j, 1)]])

    def _gen_capacity(self):
        for island in self.islands:
            u_id = island['id']
            K = island['val']
            # Collect all variables connecting to this island
            vars_u = []
            for e in self.potential_edges:
                if e['u'] == u_id or e['v'] == u_id:
                    vars_u.append(self.var_map[(e['idx'], 1)])
                    vars_u.append(self.var_map[(e['idx'], 2)])
            
            N = len(vars_u)
            # At most K
            if K < N:
                for s in itertools.combinations(vars_u, K + 1):
                    self.sat_solver.add_clause([-x for x in s])
            # At least K
            if K > 0 and (N - K + 1) > 0:
                for s in itertools.combinations(vars_u, N - K + 1):
                    self.sat_solver.add_clause(list(s))

    def _check_connectivity(self, model):
        """
        Check if the graph is connected based on the solution model.
        If not connected, save the smallest component (or the first one found)
        to generate a cut constraint.
        
        Returns: True if the graph is connected, False otherwise.
        """
        print("Checking connectivity...")
        model_set = set(model)
        adj = {i: [] for i in range(len(self.islands))}
        
        # Build the graph from the solution (only edges with at least 1 bridge)
        for e in self.potential_edges:
            if self.var_map[(e['idx'], 1)] in model_set:
                adj[e['u']].append(e['v'])
                adj[e['v']].append(e['u'])
        
        # BFS to find all connected components
        all_components = []
        remaining = set(range(len(self.islands)))
        
        while remaining:
            # Select any unvisited island
            start = next(iter(remaining))
            visited = set()
            q = [start]
            visited.add(start)
            
            # BFS to find the connected component containing the start island
            while q:
                curr = q.pop(0)
                for nxt in adj[curr]:
                    if nxt not in visited:
                        visited.add(nxt)
                        q.append(nxt)
            
            all_components.append(visited)
            remaining -= visited
        
        # If only 1 component -> graph is connected
        if len(all_components) == 1:
            return True
        
        # If more than 1 component -> save the smallest one to generate cut constraint
        # Choose the smallest component to optimize the number of constraints
        self.disconnected_component = min(all_components, key=len)
        return False

    def _add_connectivity_constraint(self):
        """
        Add a cut constraint to eliminate disconnected solutions.
        
        For subset S (disconnected_component), add CNF constraint:
            ⋁ (x_{uv,1}) where u ∈ S, v ∉ S, (u,v) ∈ E_potential
        
        Meaning: At least one bridge must connect S to the rest of the graph.
        """
        S = self.disconnected_component
        cut_clause = []
        
        # Find all edges connecting S and the rest (cut edges)
        for e in self.potential_edges:
            # Check if edge e connects an island in S with an island outside S
            u_in_S = e['u'] in S
            v_in_S = e['v'] in S
            
            # If only one endpoint belongs to S (XOR) -> this is a cut edge
            if u_in_S != v_in_S:
                cut_clause.append(self.var_map[(e['idx'], 1)])
        
        # Add constraint: at least one of the cut edges must have a bridge
        if cut_clause:
            self.sat_solver.add_clause(cut_clause)
            print(f"Adding connectivity constraint for component of size {len(S)}: {len(cut_clause)} cut edges")

# ==========================================
# PART 3: OUTPUT HANDLING (FORMATTING)
# ==========================================
def format_solution(solver, model):
    rows, cols = solver.rows, solver.cols
    # Initialize output grid with "0" strings
    out_grid = [["0" for _ in range(cols)] for _ in range(rows)]
    
    # 1. Fill island numbers
    for isl in solver.islands:
        out_grid[isl['r']][isl['c']] = str(isl['val'])
        
    # 2. Fill bridges
    model_set = set(model)
    for e in solver.potential_edges:
        v1 = solver.var_map[(e['idx'], 1)]
        v2 = solver.var_map[(e['idx'], 2)]
        
        count = 0
        if v2 in model_set: count = 2
        elif v1 in model_set: count = 1
        
        if count > 0:
            # Choose character based on style
            # Horizontal: 1='-', 2='='
            # Vertical: 1='|', 2='$'
            char = ""
            if e['type'] == 'h':
                char = "=" if count == 2 else "-"
                for c in range(e['c_min'] + 1, e['c_max']):
                    out_grid[e['r']][c] = char
            else: # Vertical
                char = "$" if count == 2 else "|"
                for r in range(e['r_min'] + 1, e['r_max']):
                    out_grid[r][e['c']] = char
    return out_grid

def process_all_files():
    generate_sample_inputs() # Step 1: Generate input files

    output_dir = os.path.join(os.path.dirname(__file__), '../output')
    output_dir = os.path.abspath(output_dir)
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    output_filename = os.path.join(output_dir, "output.txt")
    with open(output_filename, "w", encoding="utf-8") as f_out:
        # Iterate through input files
        input_dir = os.path.join(os.path.dirname(__file__), '../inputs')
        input_dir = os.path.abspath(input_dir)
        input_files = sorted([f for f in os.listdir(input_dir) if f.startswith("input-")])
        for file in input_files:
            path = os.path.join(input_dir, file)
            print(f"\nProcessing: {file}...")
            # Read file
            grid = []
            with open(path, "r") as f:
                for line in f:
                    row = [int(x.strip()) for x in line.split(",")]
                    grid.append(row)
            # Solve
            solver = HashiSolver(grid)
            model = solver.solve_process()
            
            if model:
                # Format result
                result_grid = format_solution(solver, model)
                
                # --- PRINT TO CONSOLE (Pretty format) ---
                print(f"--- Result {file} ---")
                for row in result_grid:
                    # Beautify: replace 0 with space
                    print_row = " ".join([x if x != "0" else " " for x in row])
                    print(print_row)
                
                # --- WRITE TO FILE (Python list style) ---
                f_out.write(f"Solution for {file}:\n")
                for row in result_grid:
                    # Format as: ["0", "2", "=", ...]
                    formatted_row = str(row).replace("'", '"') 
                    f_out.write(formatted_row + "\n")
                f_out.write("\n")
            else:
                print("No solution found!")
                f_out.write(f"Solution for {file}: NO SOLUTION\n\n")

    print(f"\n>> All results written to file '{output_filename}'")

if __name__ == "__main__":
    process_all_files()