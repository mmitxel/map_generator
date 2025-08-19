import numpy as np


# Creates a grid of tiles based on the voronoi diagram and its regions.
def add_terrain(vor, points, region_tags):
    grid_size = 100
    x_min, x_max = -1, 1
    y_min, y_max = -1, 1
    x_grid = np.linspace(x_min, x_max, grid_size)
    y_grid = np.linspace(y_min, y_max, grid_size)
    grid = np.zeros((grid_size, grid_size), dtype=object)

    # SEmi-random land terrain for individual tiles base don region type
    def set_tiles(terrain_type):
        if terrain_type == "mountains":
            return np.random.choice(
                ["mountains", "hills", "forests", "land"], p=[0.40, 0.30, 0.20, 0.10]
            )
        elif terrain_type == "forests":
            return np.random.choice(
                ["forests", "land", "hills", "mountains"], p=[0.70, 0.23, 0.05, 0.02]
            )
        elif terrain_type == "land":
            return np.random.choice(
                ["land", "forests", "hills", "mountains"], p=[0.89, 0.08, 0.02, 0.01]
            )
        return terrain_type

    # Function to make coastlines less uniform
    def add_water_edges(grid, grid_size):
        for i in range(grid_size):
            for j in range(grid_size):
                # If a land tile borders water on any side, it has a 20% chance to run into water as well
                if grid[i, j] != "water":
                    neighbors = [(i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)]
                    for ni, nj in neighbors:
                        if (
                            0 <= ni < grid_size
                            and 0 <= nj < grid_size
                            and grid[ni, nj] == "water"
                        ):
                            if np.random.random() < 0.20:
                                grid[i, j] = "water"
                                break

    # Function to add small islands on the sea
    def add_islands(grid, grid_size):
        for i in range(15, grid_size - 15):  # Ensure within 15 tiles from edges
            for j in range(15, grid_size - 15):  # Ensure within 15 tiles from edges
                if (
                    # Chance of 0.066% on each water tile of starting an island on it
                    grid[i, j] == "water"
                    and np.random.random() < 0.00066
                ):
                    island_size = np.random.randint(10, 40)
                    island_cells = [(i, j)]
                    # Chance on each side tile to turn it into water until the island size is reached
                    while len(island_cells) < island_size:
                        new_cells = []
                        for ni, nj in island_cells:
                            neighbors = [
                                (ni - 1, nj),
                                (ni + 1, nj),
                                (ni, nj - 1),
                                (ni, nj + 1),
                            ]
                            for ni2, nj2 in neighbors:
                                if (
                                    0 <= ni2 < grid_size
                                    and 0 <= nj2 < grid_size
                                    and grid[ni2, nj2] == "water"
                                    and np.random.random() < 0.5
                                ):
                                    new_cells.append((ni2, nj2))
                        island_cells.extend(new_cells)
                        # Remove duplicates
                        island_cells = list(set(island_cells))
                    for ni, nj in island_cells[:island_size]:
                        if 0 <= ni < grid_size and 0 <= nj < grid_size:
                            grid[ni, nj] = np.random.choice(
                                # Small islands should be relatively flat
                                ["land", "forests", "mountains", "hills"],
                                p=[0.55, 0.30, 0.05, 0.10],
                            )

    # Similar to creating islands, this creates lakes on land
    def add_lakes(grid, grid_size):
        for i in range(grid_size):
            for j in range(grid_size):
                if (
                    # HAlf the rate of islands
                    grid[i, j] in ["land", "forests", "mountains", "hills"]
                    and np.random.random() < 0.00033
                ):
                    lake_size = np.random.randint(5, 40)
                    lake_cells = [(i, j)]
                    while len(lake_cells) < lake_size:
                        new_cells = []
                        for ni, nj in lake_cells:
                            neighbors = [
                                (ni - 1, nj),
                                (ni + 1, nj),
                                (ni, nj - 1),
                                (ni, nj + 1),
                            ]
                            for ni2, nj2 in neighbors:
                                if (
                                    0 <= ni2 < grid_size
                                    and 0 <= nj2 < grid_size
                                    and grid[ni2, nj2] not in ["water"]
                                    and np.random.random() < 0.50
                                ):
                                    new_cells.append((ni2, nj2))
                        lake_cells.extend(new_cells)
                        lake_cells = list(set(lake_cells))
                    for ni, nj in lake_cells[:lake_size]:
                        if 0 <= ni < grid_size and 0 <= nj < grid_size:
                            grid[ni, nj] = "water"

    # Make plains that are next to Mountains into hill at a 66% rate, for a more natural change of elevation
    def add_hills_near_mountains(grid, grid_size):
        for i in range(grid_size):
            for j in range(grid_size):
                if grid[i, j] == "land":
                    neighbors = [(i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)]
                    for ni, nj in neighbors:
                        if (
                            0 <= ni < grid_size
                            and 0 <= nj < grid_size
                            and grid[ni, nj] == "mountains"
                        ):
                            if np.random.random() < 0.66:  # 66% chance
                                grid[i, j] = "hills"
                                break

    # Make each tile in the grid into terrain based on region
    for i in range(grid_size):
        for j in range(grid_size):
            grid_cell_center = np.array([x_grid[i], y_grid[j]])
            closest_point_index = np.argmin(
                np.linalg.norm(points - grid_cell_center, axis=1)
            )
            region_index = vor.point_region[closest_point_index]
            terrain_type = region_tags.get(region_index, "water")

            terrain_type = set_tiles(terrain_type)
            grid[i, j] = terrain_type

    add_lakes(grid, grid_size)

    # Run water edges function 3 times
    for _ in range(3):
        add_water_edges(grid, grid_size)

    add_islands(grid, grid_size)

    add_hills_near_mountains(grid, grid_size)

    return grid, grid_size, x_grid, y_grid
