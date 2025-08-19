import matplotlib.pyplot as plt
import numpy as np
from scipy.spatial import Voronoi, voronoi_plot_2d

terrain_colors = {
    "land": "lightgreen",
    "water": "royalblue",
    "mountains": "gray",
    "forests": "darkgreen",
    "hills": "saddlebrown",
}


def plot_both(vor, points, region_tags, grid, grid_size, x_grid, y_grid):
    fig, axes = plt.subplots(1, 2, figsize=(15, 7))

    ax = axes[0]
    voronoi_plot_2d(vor, ax=ax, show_points=False, show_vertices=False)
    for point_index, point in enumerate(points):
        region_index = vor.point_region[point_index]
        region = vor.regions[region_index]
        polygon = [vor.vertices[i] for i in region]
        if region_index in region_tags:
            color = terrain_colors.get(region_tags[region_index], "lightblue")
            ax.fill(*zip(*polygon), color=color, edgecolor="black")
            ax.text(
                point[0],
                point[1],
                f"{region_tags[region_index]}",
                fontsize=6,
                ha="center",
                va="center",
            )
    ax.set_xlim(-1.5, 1.5)
    ax.set_ylim(-1.5, 1.5)
    ax.set_aspect("equal", adjustable="box")
    ax.set_title("Voronoi with Colored Terrain")

    ax = axes[1]
    for i in range(grid_size):
        for j in range(grid_size):
            rect = plt.Rectangle(
                (x_grid[i], y_grid[j]),
                x_grid[1] - x_grid[0],
                y_grid[1] - y_grid[0],
                color=terrain_colors[grid[i, j]],
            )
            ax.add_patch(rect)
    ax.set_xlim(-1, 1)
    ax.set_ylim(-1, 1)
    ax.set_aspect("equal", adjustable="box")
    ax.set_title("Terrain Grid with Adjustments")

    plt.show()
