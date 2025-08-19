from grid import add_terrain
from image_generation import generate_image
from tag_regions import tag_regions
from voronoi_generation import generate_points, generate_voronoi


def generate_voronoi_diagram(
    landmass, granularity=50, mountains=3, forests=3, biome="grass"
):
    # Points for the voronoi diagram
    points = generate_points(granularity)

    # Make expanded voronoi to deal with "infinite" regions that lay oustide the bounds of the map
    final_vor, original_points = generate_voronoi(points)

    # MAke voronoi regions into diverse terrain and water based on selected parameters
    generated_landmass = tag_regions(final_vor, landmass, mountains, forests)

    # Make the grid out of the voronoi diagram for individual tiles
    grid, grid_size, x_grid, y_grid = add_terrain(
        final_vor, original_points, generated_landmass
    )

    # Make composite image mapping the grid to indivual pixelart tiles and piecing them together with PIL
    image_path = generate_image(biome, grid)

    return image_path
