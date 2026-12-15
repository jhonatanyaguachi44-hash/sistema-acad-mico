import os
from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "clave-local-cambiar-en-produccion")


def evaluar_estudiante(nombre, nota_medio_ciclo, nota_fin_ciclo, asistencia, nota_recuperacion=None):
    promedio_ciclo = (nota_medio_ciclo + nota_fin_ciclo) / 2

    if asistencia < 75:
        estado = "Reprobado"
        motivo = "Reprueba por faltas"
        promedio_final = promedio_ciclo
    elif promedio_ciclo < 4:
        estado = "Reprobado"
        motivo = "Reprueba por notas del ciclo"
        promedio_final = promedio_ciclo
    elif promedio_ciclo >= 7:
        estado = "Aprobado"
        motivo = "Aprueba con las notas del ciclo"
        promedio_final = promedio_ciclo
    else:
        if nota_recuperacion is None:
            raise ValueError("Este estudiante necesita una nota de recuperación.")
        promedio_final = (promedio_ciclo + nota_recuperacion) / 2
        if promedio_final >= 7:
            estado = "Aprobado"
            motivo = "Aprueba con el examen de recuperación"
        else:
            estado = "Reprobado"
            motivo = "Reprueba por notas con el examen de recuperación"

    return {
        "nombre": nombre,
        "nota_medio_ciclo": nota_medio_ciclo,
        "nota_fin_ciclo": nota_fin_ciclo,
        "asistencia": asistencia,
        "promedio_ciclo": round(promedio_ciclo, 2),
        "nota_recuperacion": nota_recuperacion,
        "promedio_final": round(promedio_final, 2),
        "estado": estado,
        "motivo": motivo,
    }


@app.route("/", methods=["GET", "POST"])
def index():
    estudiantes = session.get("estudiantes", [])
    error = None

    if request.method == "POST":
        try:
            nombre = request.form.get("nombre", "").strip()
            if not nombre:
                raise ValueError("Ingrese el nombre y apellido del estudiante.")

            nota_medio = float(request.form.get("nota_medio_ciclo", ""))
            nota_fin = float(request.form.get("nota_fin_ciclo", ""))
            asistencia = float(request.form.get("asistencia", ""))

            if not all(0 <= nota <= 10 for nota in (nota_medio, nota_fin)):
                raise ValueError("Las notas deben estar entre 0 y 10.")
            if not 0 <= asistencia <= 100:
                raise ValueError("La asistencia debe estar entre 0 y 100.")

            promedio = (nota_medio + nota_fin) / 2
            nota_recuperacion = None

            if asistencia >= 75 and 4 <= promedio < 7:
                valor_recuperacion = request.form.get("nota_recuperacion", "").strip()
                if not valor_recuperacion:
                    raise ValueError("Ingrese la nota del examen de recuperación.")
                nota_recuperacion = float(valor_recuperacion)
                if not 0 <= nota_recuperacion <= 10:
                    raise ValueError("La nota de recuperación debe estar entre 0 y 10.")

            estudiante = evaluar_estudiante(
                nombre, nota_medio, nota_fin, asistencia, nota_recuperacion
            )
            estudiantes.append(estudiante)
            session["estudiantes"] = estudiantes
            session.modified = True
            return redirect(url_for("index"))

        except ValueError as exc:
            error = str(exc)

    aprobados = sum(1 for e in estudiantes if e["estado"] == "Aprobado")
    reprobados = sum(1 for e in estudiantes if e["estado"] == "Reprobado")

    return render_template(
        "index.html",
        estudiantes=estudiantes,
        aprobados=aprobados,
        reprobados=reprobados,
        error=error,
    )


@app.route("/limpiar", methods=["POST"])
def limpiar():
    session["estudiantes"] = []
    return redirect(url_for("index"))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
