# Terrain Map Generator
#### Video Demo:  <URL HERE>
#### Description:
This project consists of a web-based procedural terrain map generator developed using Python. It creates composite images from various pixel art tiles to simulate expansive landforms. Users can customize parameters such as biome and shape, with the resulting image displayed directly on the same webpage.

#### Scope:
The goal of the project is to practice basic web design as well as the use of Python and documentation. For the webpage I used HTML, CSS, Flask and Javascript, though the use of each is limited as it's all displayed minimalistically in a single page. The bulk of the project is the image generation itself, for which I used different libraries of Python:  SciPy, Pillow, aand NumPy.

Since the purpose of the application is to generate somewhat realistical shapes of land, I considered various algorithms for simulating terrain. I found plenty of information online, and found [Herbert Wolverson's video on Procedural Map Generation Techniques](https://www.youtube.com/watch?v=TlLIOgWYVpI) particularly helpful. I chose Voronoi diagrams because they are easy to understand and can be computed with the SciPy library. The process I used involves generating a Voronoi diagram of 50 points randomly distributed across a limited plane. These regions are then selected algorithmically to simulate sections of land or water, as well as areas of vegetation (forests) and elevation (mountains and hills). This diagram is then converted into a two-dimensional grid, with each cell representing a small piece of land with a singular feature. An image is created by stitching together smaller images depicting each piece of land and feature, using the Pillow library.

#### Implementation
The image generation was done first and consists of five Python files, each responsible for a specific step of the process. This approach helped keep track of progress and maintain organization. It also simplified tweaking the algorithms for terrain randomization, with each file handling a specific part.

The program runs from the **main.py** file, which calls functions from each of the other files separately:

- **voronoi_generation.py** - Generate the Voronoi diagram
- **tag_regions.py** - Apply the selected terrain parameters to the diagram 
- **grid.py** - Convert the diagram into a grid 
- **image_generation.py** - Create image with the data from the grid

Additionally I made a **plotting.py** file for plotting the diagram and grid for the purposes of testing and visualization that is included in the project but not used in the final application.

#### Voronoi Generation _(voronoi_generation.py)_

A set of fifty points is generated at random to create a Voronoi diagram using the SciPy library, covering an area from -1 to 1. The diagram creates a map of polygonal shapes (regions) representing the space nearest to each point. To handle 'infinite' regions (regions with vertices outside the map's bounds that  cause various out-of-bounds and visualization errors), I followed a solution found in [this Stack Overflow discussion](https://stackoverflow.com/questions/59869376/calculating-the-infinity-points-edges-of-the-delaunay-triangulation). The solution involves enhancing the original list of points with reflected points mirroring those near the edges of the map. These extra points create regions whose limits fall on the edges of the map, making the inner regions on the edges' limits fall within the map as well. Finally, the augmented set of points is used to call the SciPy Voronoi function to generate the diagram. Finally we use the augmented set of points to call the SciPy `Voronoi` to get our diagram.

#### Turning the diagram into a terrain map _(tag_regions.py)_

Next, we use options chosen by the user to determine the appearance of the terrain map. The user can select different shapes (_inland, coast, island, archipelago or peninsula_), various levels of forests and mountains, and a biome for the entire image (_graslands, snow, desert, swamp, ashlands_ or a fantasy _blight_ option.)

Depending on the type of landmass, different algorithms will be called to select various regions on the voronoi and _tag_ them as either water or land, selecting randomly and dynamically regions to turn into _water_, with shared and specific functions for each type. The file then changes _land_ regions to _mountains_ or _forests_ (or leaves them as they are) based on probabilities corresponsding to the selected forests and mountains levels.

#### Generating the grid _(grid.py)_

This step involves converting the diagram into a grid and adding detail and granularity. A 100 x 100 grid is created, with each cell representing a small piece of land. The Voronoi diagram is divided into 100 x 100 sections. Each cell's terrain value is assigned based on its corresponding region, with some random chance for variation.

Further adjustments add variation in terrain features. For example, land tiles adjacent to water tiles have a small chance of converting to water tiles to make more irregular coastlines. Hills are added next to lone mountains, and islands and lakes are introduced randomly for enhanced diversity.

#### Making composite image _(image_generation.py)_

The final step is the image generation. This file loads the tileset files depending on biome selected, and makes a new image with the dimensions of the grid multiplied by the size in pixels of the tiles. Additional space prevents unwanted cropping. The program loops over the grid and uses the `crop` and `paste` functions of the `Image` module of Pillow to stitch tiles together, forming the final composite image. For land cells, one of four random tile images is chosen for each terrain type. Water cells use specific tiles based on neighboring cells' terrain to accurately represent coastlines and other features.

The images I used for this project are tilesets created by Daniel Kole, available at https://isotileuniverse.itch.io/

#### Interface and backend _(index.html, styles.css, app.py)_

The application is used via a single web page that takes the user's options for generating the terrain map with buttons for biome and landmass type and sliders for forests and mountains, it generates an image with these inputs and routes the result with Flask while keeping the previously selected options. Additionally, it uses some Javascript to dynamically update sliders and buttons in mutually exclusive options.