import random

import numpy as np

region_tag = {}


def expand_water(vor, times):
    # Pick one random water region touching land and turn its neighbors into water.
    # With help from Windows Copilot to figure out how to tell neighbors in a voronoi diagram
    selected_water_regions = []

    for _ in range(times):
        water_next_to_land = []
        for region_index, tag in region_tag.items():
            if tag == "water":
                for neighbor_index, neighbor_region in enumerate(vor.regions):
                    if (
                        neighbor_index != region_index
                        and len(neighbor_region) > 0
                        and -1 not in neighbor_region
                    ):
                        # Loop through each vertex in the region
                        for vertex_index in neighbor_region:
                            # To see if they're within the bounds of the map
                            if vertex_index >= 0 and vertex_index < len(vor.vertices):
                                if (
                                    # If region is valid and the vertex is sharesd that means the regions border each other
                                    region_index < len(vor.regions)
                                    and vertex_index in vor.regions[region_index]
                                    # If the neighbor is land
                                    and region_tag.get(neighbor_index, "land") == "land"
                                ):
                                    # Add it to the list of valid water regions
                                    water_next_to_land.append(region_index)
                                    break

        # If any region found then take the list and pick one at random
        if water_next_to_land:
            selected_water_region = random.choice(water_next_to_land)
            selected_water_regions.append(selected_water_region)

    # Select land regions bordering the random pick and make them water
    for selected_water_region in selected_water_regions:
        for neighbor_index, neighbor_region in enumerate(vor.regions):
            if (
                neighbor_index != selected_water_region
                and len(neighbor_region) > 0
                and -1 not in neighbor_region
            ):
                for vertex_index in neighbor_region:
                    if vertex_index >= 0 and vertex_index < len(vor.vertices):
                        if (
                            selected_water_region < len(vor.regions)
                            and vertex_index in vor.regions[selected_water_region]
                            and region_tag.get(neighbor_index, "land") == "land"
                        ):
                            region_tag[neighbor_index] = "water"
                            break


def tag_regions(vor, landmass, mountains, forests):
    # Default all regions to 'land'
    for region_index, region in enumerate(vor.regions):
        region_tag[region_index] = "land"

    # Tag all regions on one edge selected at random to water if coast
    if landmass == "coast":
        edges = ["bottom", "top", "left", "right"]
        edge_to_convert = random.choice(edges)

        for region_index, region in enumerate(vor.regions):
            for vertex_index in vor.regions[region_index]:
                if vertex_index >= 0 and vertex_index < len(vor.vertices):
                    vertex = vor.vertices[vertex_index]
                    if (
                        # If any vertex in region is on one of the edges (x or y equals 1 or -1)
                        (edge_to_convert == "bottom" and vertex[1] <= -1)
                        or (edge_to_convert == "top" and vertex[1] >= 1)
                        or (edge_to_convert == "left" and vertex[0] <= -1)
                        or (edge_to_convert == "right" and vertex[0] >= 1)
                    ):
                        # Convert selected edge region to water
                        region_tag[region_index] = "water"
                        break

    # Tag edge regions as 'water' for island, archipelago and peninsula
    if landmass in ["island", "peninsula", "archipelago"]:
        edge_regions = []
        # Check each vertex in each region
        for region_index, region in enumerate(vor.regions):
            for vertex_index in region:
                if vertex_index >= 0 and vertex_index < len(vor.vertices):
                    vertex = vor.vertices[vertex_index]
                    if (
                        # If any vertex in region is on one of the edges (x or y equals 1 or -1)
                        vertex[0] <= -1
                        or vertex[0] >= 1
                        or vertex[1] <= -1
                        or vertex[1] >= 1
                    ):
                        # Turn region into water
                        edge_regions.append(region_index)
                        region_tag[region_index] = "water"
                        break

        # For peninsula randomly choose one edge to convert water regions back to land
        if landmass == "peninsula":
            edges = ["bottom", "top", "left", "right"]
            edge_to_convert = random.choice(edges)

            for region_index in edge_regions:
                for vertex_index in vor.regions[region_index]:
                    if vertex_index >= 0 and vertex_index < len(vor.vertices):
                        vertex = vor.vertices[vertex_index]
                        if (
                            (edge_to_convert == "bottom" and vertex[1] <= -1)
                            or (edge_to_convert == "top" and vertex[1] >= 1)
                            or (edge_to_convert == "left" and vertex[0] <= -1)
                            or (edge_to_convert == "right" and vertex[0] >= 1)
                        ):
                            region_tag[region_index] = "land"
                            break

        # For Archipelago take two thirds of land regions and turn them into water
        if landmass == "archipelago":
            non_edge_regions = []

            for region_index, region in enumerate(vor.regions):
                for vertex_index in region:
                    if vertex_index >= 0 and vertex_index < len(vor.vertices):
                        vertex = vor.vertices[vertex_index]
                        if (
                            # If no vertex in region is on one of the edges (x or y equals 1 or -1)
                            vertex[0] > -1
                            and vertex[0] < 1
                            and vertex[1] > -1
                            and vertex[1] < 1
                        ):
                            # Turn non edge region into water at a chance of 70%
                            non_edge_regions.append(region_index)

                            if random.random() < 7 / 10:
                                region_tag[region_index] = "water"
                            break

    # Final pass to add more water regions to get irregular shapes on coastlines
    if landmass == "island":
        expand_water(vor, times=12)
    elif landmass == "peninsula":
        expand_water(vor, times=18)
    elif landmass == "coast":
        expand_water(vor, times=6)
        expand_water(vor, times=3)

    # Chance of mountains or forests based on selected levels, each level is 20%
    options = ["mountains", "forests", "land"]
    probabilities = [mountains * 0.2, forests * 0.2, 1 - ((mountains + forests) * 0.2)]

    # Distribute regions based on probabilities
    for region_index, region in enumerate(vor.regions):
        if region_tag[region_index] == "land":
            region_tag[region_index] = random.choices(options, probabilities)[0]

    return region_tag
