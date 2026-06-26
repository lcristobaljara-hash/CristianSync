from flask import Flask, render_template, request, redirect, session, flash
import sqlite3
from datetime import datetime

app = Flask(__name__)
import os

print("=" * 50)
print("APP EJECUTÁNDOSE DESDE:")
print(os.path.abspath(__file__))
print("=" * 50)

app.secret_key = "lamport2026"

DATABASE = "cristian.db"


# ============================
# CONEXIÓN A SQLITE
# ============================

def conectar():
    conexion = sqlite3.connect(DATABASE)
    conexion.row_factory = sqlite3.Row
    return conexion

# ============================
# CONVERTIR SQLITE A DICCIONARIO
# ============================

def convertir_lista(filas):
    return [dict(fila) for fila in filas]



# ============================
# LOGIN
# ============================

@app.route("/", methods=["GET","POST"])

def login():

    if request.method == "POST":

        usuario = request.form["usuario"]
        password = request.form["password"]

        conexion = conectar()
        cursor = conexion.cursor()

        cursor.execute("""
            SELECT *
            FROM usuarios
            WHERE usuario=? AND password=?
        """,(usuario,password))

        cliente = cursor.fetchone()

        conexion.close()

        if cliente:

            session["id"] = cliente["id"]
            session["nombre"] = cliente["nombre"]

            return redirect("/inicio")

        return render_template(
            "login.html",
            mensaje="Usuario incorrecto"
        )

    return render_template("login.html")


# ============================
# REGISTRO
# ============================

@app.route("/registro",methods=["GET","POST"])

def registro():

    if request.method=="POST":

        nombre = request.form["nombre"]
        usuario = request.form["usuario"]
        password = request.form["password"]

        conexion = conectar()
        cursor = conexion.cursor()

        cursor.execute("""
            INSERT INTO usuarios

            (nombre,usuario,password)

            VALUES(?,?,?)
        """,(nombre,usuario,password))

        conexion.commit()

        conexion.close()

        return redirect("/")

    return render_template("registro.html")


# ============================
# INICIO
# ============================

@app.route("/inicio")
def inicio():

    if "id" not in session:
        return redirect("/")

    conexion = conectar()

    servidor = conexion.execute("""
        SELECT hora
        FROM servidor
        LIMIT 1
    """).fetchone()

    equipos = convertir_lista(
        conexion.execute("""
            SELECT *
            FROM equipos
            ORDER BY id
        """).fetchall()
    )

    conexion.close()

    return render_template(
        "inicio.html",
        nombre=session["nombre"],
        hora_servidor=servidor["hora"],
        equipos=equipos
    )

# ============================
# SINCRONIZAR EQUIPO
# ============================

@app.route("/sincronizar/<int:id>", methods=["POST"])
def sincronizar(id):

    conexion = conectar()

    # Obtener hora del servidor
    servidor = conexion.execute("""
        SELECT hora
        FROM servidor
        LIMIT 1
    """).fetchone()

    hora_servidor = datetime.now().strftime("%H:%M:%S")

    conexion.execute("""
    UPDATE servidor
    SET hora=?
    WHERE id=1
""", (hora_servidor,))

    # Obtener equipo
    equipo = conexion.execute("""
        SELECT *
        FROM equipos
        WHERE id=?
    """, (id,)).fetchone()

    hora_anterior = equipo["hora_local"]

    # Simulación del algoritmo de Cristian:
    # El equipo ajusta su reloj a la hora del servidor.
    conexion.execute("""
        UPDATE equipos
        SET hora_local=?
        WHERE id=?
    """, (hora_servidor, id))

    # Guardar el historial de sincronización
    conexion.execute("""
        INSERT INTO sincronizaciones
        (equipo_id, hora_anterior, hora_servidor, hora_sincronizada)
        VALUES (?,?,?,?)
    """, (
        id,
        hora_anterior,
        hora_servidor,
        hora_servidor
    ))

    conexion.commit()
    conexion.close()

    return redirect("/inicio")
    
# ============================
# HISTORIAL DE SINCRONIZACIONES
# ============================


@app.route("/historial")
def historial():

    if "id" not in session:
        return redirect("/")

    conexion = conectar()

    historial = convertir_lista(
        conexion.execute("""
            SELECT
                sincronizaciones.id,
                equipos.nombre,
                sincronizaciones.hora_anterior,
                sincronizaciones.hora_servidor,
                sincronizaciones.hora_sincronizada,
                sincronizaciones.fecha

            FROM sincronizaciones

            JOIN equipos
                ON equipos.id = sincronizaciones.equipo_id

            ORDER BY sincronizaciones.fecha DESC
        """).fetchall()
    )

    conexion.close()

    return render_template(
        "historial.html",
        historial=historial,
        nombre=session["nombre"]
    )


# ============================
# CERRAR SESIÓN
# ============================

@app.route("/logout")

def logout():

    session.clear()

    return redirect("/")


# ============================

import os

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )