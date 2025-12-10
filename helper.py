import os

def read_grid_from_file(path):
    grid = []
    with open(path, "r") as f:
        for line in f:
            row = [int(x.strip()) for x in line.split(",")]
            grid.append(row)
    return grid

def format_solution(solver, model):
    """
    Format the solution into a grid of characters.
    Requires solver to have 'rows', 'cols', 'islands', 'potential_edges', 'var_map'.
    """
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
