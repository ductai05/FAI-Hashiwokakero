import os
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
        # Place the first island randomly
        start_r = random.randint(0, self.height - 1)
        start_c = random.randint(0, self.width - 1)
        self.grid[start_r][start_c] = 0
        self.islands.append((start_r, start_c))
        self.used_cells.add((start_r, start_c))

        attempts = 0
        # Loop to expand islands
        while len(self.islands) < self.target_islands and attempts < 1000:
            attempts += 1
            src_r, src_c = random.choice(self.islands)
            directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]
            random.shuffle(directions)
            
            found_move = False
            for dr, dc in directions:
                # Random island distance from 2 to min(width, height)
                dist = random.randint(2, max(self.width, self.height) // 2)
                dst_r, dst_c = src_r + dr * dist, src_c + dc * dist
                
                # Check validity
                if not self._is_valid_pos(dst_r, dst_c):
                    continue
                
                if (dst_r, dst_c) in self.used_cells:
                    continue

                path = self._get_path_cells(src_r, src_c, dst_r, dst_c)
                if any(cell in self.used_cells for cell in path):
                    continue

                # --- IF VALID, CONNECT BRIDGE ---
                bridges = random.choice([1, 2]) # 1 or 2 bridges
                if self.grid[src_r][src_c] + bridges > 8: continue
                self.grid[src_r][src_c] += bridges
                
                self.grid[dst_r][dst_c] = bridges 
                
                self.islands.append((dst_r, dst_c))
                self.used_cells.add((dst_r, dst_c))
                for cell in path:
                    self.used_cells.add(cell)
                
                found_move = True
                break
            
            if not found_move:
                pass

        return self.grid

    def print_grid(self):
        print(f"--- Generated Map ({len(self.islands)} islands) ---")
        for row in self.grid:
            print("  ".join([str(x) if x > 0 else "." for x in row]))
            
    def save_to_file(self, filename):
        with open(filename, "w") as f:
            for row in self.grid:
                f.write(", ".join(map(str, row)) + "\n")
        print(f"Saved to {filename}")


def generate_sample_inputs():
    input_dir = 'inputs/'

    if not os.path.exists(input_dir):
        os.makedirs(input_dir)
        print(f"Created directory: {input_dir}")

    print("Generating 10 custom puzzles...")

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
        # Scale max islands with width to avoid empty range for large grids
        upper_bound = min(max(30, w), w * h // 4)
        num_islands = random.randint(max(5, w // 2), upper_bound)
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