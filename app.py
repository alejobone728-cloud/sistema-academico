import os
from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "clave-local-para-pruebas")


def calcular_resultado(nombre, nota_parcial, nota_final, asistencia, nota_supletoria=None):
    """Evalúa a un estudiante usando las condiciones solicitadas en clase."""
    promedio = (nota_parcial + nota_final) / 2

    if asistencia < 75:
        resultado = "Reprueba por faltas"
        promedio_supletorio = None
    elif promedio < 4:
        resultado = "Reprueba por notas"
        promedio_supletorio = None
    elif promedio >= 7:
        resultado = "Aprueba"
        promedio_supletorio = None
    elif nota_supletoria is None:
        resultado = "Pendiente de recuperación"
        promedio_supletorio = None
    else:
        promedio_supletorio = (promedio + nota_supletoria) / 2
        resultado = (
            "Aprueba con recuperación"
            if promedio_supletorio >= 7
            else "Reprueba con recuperación"
        )

    return {
        "nombre": nombre,
        "nota_parcial": nota_parcial,
        "nota_final": nota_final,
        "asistencia": asistencia,
        "promedio": round(promedio, 2),
        "promedio_supletorio": (
            round(promedio_supletorio, 2)
            if promedio_supletorio is not None else "—"
        ),
        "resultado": resultado,
    }


@app.route("/", methods=["GET", "POST"])
def inicio():
    estudiantes = session.get("estudiantes", [])
    mensaje_error = None

    if request.method == "POST":
        accion = request.form.get("accion", "registrar")

        if accion == "reiniciar":
            session["estudiantes"] = []
            return redirect(url_for("inicio"))

        try:
            nombre = request.form.get("nombre", "").strip()
            nota_parcial = float(request.form.get("nota_parcial", ""))
            nota_final = float(request.form.get("nota_final", ""))
            asistencia = float(request.form.get("asistencia", ""))
            supletorio_texto = request.form.get("nota_supletoria", "").strip()

            if not nombre:
                raise ValueError("Escriba el nombre del estudiante.")
            if not (0 <= nota_parcial <= 10 and 0 <= nota_final <= 10):
                raise ValueError("Las notas deben estar entre 0 y 10.")
            if not 0 <= asistencia <= 100:
                raise ValueError("La asistencia debe estar entre 0 y 100.")

            promedio = (nota_parcial + nota_final) / 2
            necesita_supletorio = asistencia >= 75 and 4 <= promedio < 7

            nota_supletoria = None
            if necesita_supletorio:
                if not supletorio_texto:
                    raise ValueError(
                        "Este estudiante necesita una nota de recuperación."
                    )
                nota_supletoria = float(supletorio_texto)
                if not 0 <= nota_supletoria <= 10:
                    raise ValueError("La nota de recuperación debe estar entre 0 y 10.")

            registro = calcular_resultado(
                nombre, nota_parcial, nota_final, asistencia, nota_supletoria
            )
            estudiantes.append(registro)
            session["estudiantes"] = estudiantes
            return redirect(url_for("inicio"))

        except ValueError as error:
            mensaje_error = str(error)

    cantidad = len(estudiantes)
    aprobados = sum(
        1 for estudiante in estudiantes
        if estudiante["resultado"].startswith("Aprueba")
    )
    reprobados = cantidad - aprobados

    return render_template(
        "index.html",
        estudiantes=estudiantes,
        cantidad=cantidad,
        aprobados=aprobados,
        reprobados=reprobados,
        mensaje_error=mensaje_error,
    )


if __name__ == "__main__":
    puerto = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=puerto, debug=False)
