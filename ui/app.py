from flask import Flask, render_template, request, jsonify
import pandas as pd
import math
import requests

app = Flask(__name__)

# Load bearing dataset
df = pd.read_csv("../catalog_cleaned.csv")

# Standard shaft sizes
STANDARD_SHAFT_SIZES = [5, 6, 8, 10, 12, 15, 17, 20, 25, 30, 35, 40, 45, 50]

@app.route("/", methods=["GET", "POST"])
def index():
    results_html = None
    error = None

    if request.method == "POST":
        try:
            # Read Inputs
            Fr = float(request.form["Fr"])
            Fa = float(request.form.get("Fa", 0))
            L10h = float(request.form["L10h"])
            n = float(request.form["n"])
            d = float(request.form["d"])
            Dmax = request.form.get("Dmax", None)
            min_cost = request.form.get("min_cost", None)
            max_cost = request.form.get("max_cost", None)
            lead_time = request.form.get("lead_time", None)
            material = request.form.get("material", None)

            # Validate shaft size
            if d not in STANDARD_SHAFT_SIZES:
                return render_template("index.html", results=None,
                                       error=f"Shaft diameter {d} mm is not standard. Allowed: {STANDARD_SHAFT_SIZES}")

            # Calculate required dynamic load rating
            L10 = L10h * 60 * n
            P = Fr + 0.5 * Fa
            Creq = P * math.pow(L10, 1 / 3)

            bearings = df.copy()

            # Geometry constraint
            bearings = bearings[abs(bearings["d"] - d) <= 1]

            # Load requirement (allowing 70% flexibility)
            bearings = bearings[bearings["Dynamic Load (C)"] >= Creq * 0.7]

            # Optional filters
            if Dmax:
                bearings = bearings[bearings["D"] <= float(Dmax)]
            if min_cost:
                bearings = bearings[bearings["Price"] >= float(min_cost)]
            if max_cost:
                bearings = bearings[bearings["Price"] <= float(max_cost)]
            if lead_time:
                bearings = bearings[bearings["Lead Time"] <= float(lead_time)]
            if material:
                bearings = bearings[bearings["Material"].str.contains(material, case=False)]

            if bearings.empty:
                return render_template("index.html", results=None,
                    error=f"No compliant bearings found. Required Creq = {round(Creq,2)} kN")

            bearings["Score"] = (
                (bearings["Dynamic Load (C)"] / Creq) * 0.6 +
                (1 / bearings["Price"]) * 0.4
            )

            bearings = bearings.sort_values(by="Score", ascending=False)

            results_html = bearings.to_html(classes="table table-striped table-hover", index=False)

        except Exception as e:
            return render_template("index.html", results=None, error=str(e))

    return render_template("index.html", results=results_html, error=error)


@app.route("/ask_ai", methods=["POST"])
def ask_ai():
    data = request.get_json()
    query = data.get("query")

    try:
        # Query Ollama server
        response = requests.post(
            "http://127.0.0.1:4000/api/generate",
            json={"model": "mistral", "prompt": query, "stream": False},
            timeout=60
        )

        result = response.json()
        reply = result.get("response", "No response available")

        return jsonify({"response": reply})

    except Exception as e:
        return jsonify({"response": "AI Error: " + str(e)})


if __name__ == "__main__":
    app.run(debug=True, port=8000)
