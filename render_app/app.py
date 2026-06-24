from flask import Flask, render_template, request
import pandas as pd
import joblib
import json
from pathlib import Path

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "modelo_randomforest.joblib"
INFO_PATH = BASE_DIR / "modelo_info.json"

modelo = joblib.load(MODEL_PATH)

with open(INFO_PATH, "r", encoding="utf-8") as f:
    modelo_info = json.load(f)

EXTER_QUAL_MAP = {
    "Ex": 0,
    "Fa": 1,
    "Gd": 2,
    "Po": 3,
    "TA": 4
}

EXTER_QUAL_OPTIONS = ["Ex", "Gd", "TA", "Fa", "Po"]


def validar_entrada(overall_qual, gr_liv_area, garage_cars, exter_qual, garage_area, total_bsmt_sf):
    errores = []

    if overall_qual < 1 or overall_qual > 10:
        errores.append("La calidad general debe estar entre 1 y 10.")

    if gr_liv_area <= 0:
        errores.append("El área habitable debe ser mayor que cero.")

    if garage_cars < 0 or garage_cars > 5:
        errores.append("La capacidad del garaje debe estar entre 0 y 5 autos.")

    if exter_qual not in EXTER_QUAL_MAP:
        errores.append("La calidad exterior seleccionada no es válida.")

    if garage_area < 0:
        errores.append("El área del garaje no puede ser negativa.")

    if total_bsmt_sf < 0:
        errores.append("El área total del sótano no puede ser negativa.")

    return errores


@app.route("/", methods=["GET", "POST"])
def index():
    resultado = None
    errores = []

    valores = {
        "overall_qual": "6",
        "gr_liv_area": "1442",
        "garage_cars": "2",
        "exter_qual": "Gd",
        "garage_area": "480",
        "total_bsmt_sf": "990"
    }

    if request.method == "POST":
        valores = {
            "overall_qual": request.form.get("overall_qual", ""),
            "gr_liv_area": request.form.get("gr_liv_area", ""),
            "garage_cars": request.form.get("garage_cars", ""),
            "exter_qual": request.form.get("exter_qual", ""),
            "garage_area": request.form.get("garage_area", ""),
            "total_bsmt_sf": request.form.get("total_bsmt_sf", "")
        }

        try:
            overall_qual = float(valores["overall_qual"])
            gr_liv_area = float(valores["gr_liv_area"])
            garage_cars = float(valores["garage_cars"])
            exter_qual = valores["exter_qual"]
            garage_area = float(valores["garage_area"])
            total_bsmt_sf = float(valores["total_bsmt_sf"])

            errores = validar_entrada(overall_qual, gr_liv_area, garage_cars, exter_qual, garage_area, total_bsmt_sf)

            if not errores:
                datos = pd.DataFrame([{
                    "Overall Qual": overall_qual,
                    "Gr Liv Area": gr_liv_area,
                    "Garage Cars": garage_cars,
                    "Exter Qual": EXTER_QUAL_MAP[exter_qual],
                    "Garage Area": garage_area,
                    "Total Bsmt SF": total_bsmt_sf
                }])

                prediccion = modelo.predict(datos)[0]
                resultado = f"${prediccion:,.2f} USD"

        except ValueError:
            errores.append("Todos los campos numéricos deben contener valores válidos.")

    return render_template("index.html", resultado=resultado, errores=errores, valores=valores, modelo_info=modelo_info, exter_qual_options=EXTER_QUAL_OPTIONS)


if __name__ == "__main__":
    app.run(debug=True)
