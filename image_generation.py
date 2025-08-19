import random

import numpy as np
from PIL import Image


def generate_image(biome, grid):
    # Load the images depending on biome
    land_img = Image.open("static/images/tilesets/land_" + biome + ".png").convert(
        "RGBA"
    )
    mount_img = Image.open("static/images/tilesets/mount_" + biome + ".png").convert(
        "RGBA"
    )
    sea0_img = Image.open("static/images/tilesets/sea0_" + biome + ".png").convert(
        "RGBA"
    )
    sea1_img = Image.open("static/images/tilesets/sea1_" + biome + ".png").convert(
        "RGBA"
    )

    # Tile size, "isometric" as used in pixel art
    tile_width = 64
    tile_height = 32

    # Tile location coordinates in image files
    top_tiles = [
        (0, 0, 64, 144),
        (64, 0, 128, 144),
        (128, 0, 192, 144),
        (192, 0, 256, 144),
    ]

    bottom_tiles = [
        (0, 128, 64, 272),
        (64, 128, 128, 272),
        (128, 128, 192, 272),
        (192, 128, 256, 272),
    ]

    # Coordinates for cropping tiles from each image
    terrain_tiles = {
        "land": top_tiles,
        "forests": bottom_tiles,
        "mountains": bottom_tiles,
        "hills": top_tiles,
    }

    # Dictionary to map terrain to its respective image
    terrain_images = {
        "land": land_img,
        "forests": land_img,
        "mountains": mount_img,
        "hills": mount_img,
    }

    # Get the size of one side of the grid
    grid_size = grid.shape[0]

    # Create a new image to paste each tile, with extra space for overlapping fetures (trees and mountains)
    composite_width = grid_size * tile_width
    composite_height = grid_size * tile_height + tile_height + 64
    composite_image = Image.new("RGBA", (composite_width, composite_height))

    for i in range(grid_size):
        for j in range(grid_size):
            terrain = grid[i, j]

            if terrain != "water":
                source_image = terrain_images[terrain]
                # Randomly select one of the four tiles we have for each terrain type if land
                crop_box = random.choice(terrain_tiles[terrain])

            # Water tiles are more complicated as they include overlapping land on any sides
            else:
                neighbors = ""
                # We'll check each neighboring tile and make a 4-letter string that tells us what water tile we need; W for water and L for land
                if i >= grid_size - 1 or grid[i + 1, j] == "water":
                    neighbors += "W"
                else:
                    neighbors += "L"

                if j >= grid_size - 1 or grid[i, j + 1] == "water":
                    neighbors += "W"
                else:
                    neighbors += "L"

                if i == 0 or grid[i - 1, j] == "water":
                    neighbors += "W"
                else:
                    neighbors += "L"

                if j == 0 or grid[i, j - 1] == "water":
                    neighbors += "W"
                else:
                    neighbors += "L"

                # Select the appropriate tile based on neighbors, clockwise from the bottom-right side
                match neighbors:
                    case "WWWW":
                        source_image = sea1_img
                        crop_box = top_tiles[0]
                    case "WWWL":
                        source_image = sea1_img
                        crop_box = top_tiles[1]
                    case "WWLW":
                        source_image = sea1_img
                        crop_box = top_tiles[2]
                    case "WLWW":
                        source_image = sea1_img
                        crop_box = top_tiles[3]
                    case "LWWW":
                        source_image = sea1_img
                        crop_box = bottom_tiles[0]
                    case "WWLL":
                        source_image = sea1_img
                        crop_box = bottom_tiles[1]
                    case "WLLW":
                        source_image = sea1_img
                        crop_box = bottom_tiles[2]
                    case "LWWL":
                        source_image = sea1_img
                        crop_box = bottom_tiles[3]
                    case "LLLL":
                        source_image = sea0_img
                        crop_box = top_tiles[0]
                    case "LWLL":
                        source_image = sea0_img
                        crop_box = top_tiles[1]
                    case "WLLL":
                        source_image = sea0_img
                        crop_box = top_tiles[2]
                    case "LLWL":
                        source_image = sea0_img
                        crop_box = top_tiles[3]
                    case "LLLW":
                        source_image = sea0_img
                        crop_box = bottom_tiles[0]
                    case "LWLW":
                        source_image = sea0_img
                        crop_box = bottom_tiles[1]
                    case "WLWL":
                        source_image = sea0_img
                        crop_box = bottom_tiles[2]
                    case "LLWW":
                        source_image = sea0_img
                        crop_box = bottom_tiles[3]

            # Crop the tile from the source image
            tile_cropped = source_image.crop(crop_box)

            # Calculate isometric coordinates
            iso_x = (i - j) * (tile_width // 2) + composite_width // 2
            iso_y = (i + j) * (
                tile_height // 2
            ) - tile_height  # Adjust for full tile height

            if terrain == "water":
                iso_y += 14

            # Paste the cropped tile into the composite image at isometric coordinates
            composite_image.paste(
                tile_cropped, (iso_x - int(tile_width / 2), iso_y), tile_cropped
            )

    # Save or display the composite image
    image_path = "static/images/generated_maps/composite_image.png"
    composite_image.save(image_path)

    return image_path
