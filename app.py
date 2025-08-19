from flask import Flask, redirect, render_template, request, url_for

from main import generate_voronoi_diagram

app = Flask(__name__)


@app.route("/")
def index():
    return render_template(
        "index.html", biome=None, landmass=None, mountains=0, forests=0
    )


@app.route("/generate", methods=["POST"])
def generate():
    biome = request.form["biome"]
    landmass = request.form["landmass"]
    mountains = int(request.form["mountains"])
    forests = int(request.form["forests"])

    if mountains + forests > 5:
        if mountains > forests:
            mountains = 5 - forests
        else:
            forests = 5 - mountains

    map_image_path = generate_voronoi_diagram(
        landmass, mountains=mountains, forests=forests, biome=biome
    )

    return render_template(
        "index.html",
        map_image_path=map_image_path,
        biome=biome,
        landmass=landmass,
        mountains=mountains,
        forests=forests,
    )


if __name__ == "__main__":
    app.run(debug=True)
