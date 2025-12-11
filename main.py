import os
from modules.input_generator import generate_sample_inputs
from modules.solvers.astar_solver import AStarSolver
from modules.solvers.backtracking_solver import BacktrackingSolver
from modules.solvers.brute_force_solver import BruteForceSolver
from modules.solvers.pysat_solver import PySatSolver
from helper import read_grid_from_file, format_solution

def process_all_files():
    generate_sample_inputs() # Step 1: Generate input files

    output_dir = os.path.join(os.path.dirname(__file__), 'output')
    output_dir = os.path.abspath(output_dir)
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    output_filename = os.path.join(output_dir, "output.txt")
    
    with open(output_filename, "w", encoding="utf-8") as f_out:
        # Iterate through input files
        input_dir = os.path.join(os.path.dirname(__file__), 'inputs')
        input_dir = os.path.abspath(input_dir)
        input_files = sorted([f for f in os.listdir(input_dir) if f.startswith("input-")])
        for file in input_files:
            path = os.path.join(input_dir, file)
            print(f"\nProcessing: {file}...")
            
            # Read file
            grid = read_grid_from_file(path)
            
            solver = AStarSolver(grid)
            model = solver.solve()
            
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
