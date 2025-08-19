import numpy as np
from scipy.spatial import Voronoi


# This creates additional points outside the diagram we'll use, so that new regions are created otuside of it that limit the original regions to
# within the diagram, otherwise we get bounding errors and other errors.
# As suggested in https://stackoverflow.com/questions/59869376/calculating-the-infinity-points-edges-of-the-delaunay-triangulation
def reflect_points(points):
    reflected = []
    for point in points:
        # Reflect across each side
        reflected.append([2 - point[0], point[1]])
        reflected.append([-2 - point[0], point[1]])
        reflected.append([point[0], 2 - point[1]])
        reflected.append([point[0], -2 - point[1]])
    return np.array(reflected)


def generate_points(granularity):
    points = np.random.rand(granularity, 2) * 2 - 1
    return points


def generate_voronoi(points):
    # Create initial Voronoi diagram
    vor = Voronoi(points)

    # Identify points with infinite regions or outside bounding domain
    points_to_reflect = points[
        [
            # Check each region for vertices in -1 (infinite)
            any(v == -1 for v in vor.regions[vor.point_region[i]])
            for i in range(len(points))
        ]
    ]

    # Reflect points and add to original points
    reflected_points = reflect_points(points_to_reflect)
    augmented_points = np.vstack([points, reflected_points])

    # Create final Voronoi diagram with augmented set of points
    final_vor = Voronoi(augmented_points)

    return final_vor, points
