from flask import Flask, render_template, request, redirect, session, flash
import sqlite3
from datetime import datetime

app = Flask(__name__)

app.secret_key = "lamport2026"

DATABASE = "pedidos.db"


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
# GENERAR TICKET LAMPORT
# ============================

def generar_ticket():

    conexion = conectar()

    cursor = conexion.cursor()

    cursor.execute("""

    SELECT ticket

    FROM pedidos

    ORDER BY ticket DESC

    LIMIT 1

    """)

    fila = cursor.fetchone()

    conexion.close()

    if fila is None:

        return 1

    return fila["ticket"] + 1


def calcular_total(comida_id, cantidad):

    conexion = conectar()

    cursor = conexion.cursor()

    cursor.execute("""
        SELECT precio
        FROM comidas
        WHERE id=?
    """, (comida_id,))

    comida = cursor.fetchone()

    conexion.close()

    if comida:
        return comida["precio"] * cantidad

    return 0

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

        FROM clientes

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

        INSERT INTO clientes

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

    comidas = convertir_lista(
        conexion.execute("""
            SELECT *
            FROM comidas
        """).fetchall()
    )

    pedidos = convertir_lista(
        conexion.execute("""
            SELECT
                pedidos.ticket,
                pedidos.estado,
                pedidos.total,
                detalle_pedido.cantidad,
                comidas.nombre

            FROM pedidos

            JOIN detalle_pedido
                ON pedidos.id = detalle_pedido.pedido_id

            JOIN comidas
                ON comidas.id = detalle_pedido.comida_id

            WHERE pedidos.cliente_id=?

            ORDER BY pedidos.ticket DESC
        """, (session["id"],)).fetchall()
    )

    conexion.close()

    return render_template(
        "inicio.html",
        comidas=comidas,
        pedidos=pedidos,
        nombre=session["nombre"],
        turno_actual=generar_ticket()-1
    )

    
# ============================
# REGISTRAR PEDIDO
# ============================
@app.route("/pedido", methods=["POST"])
def pedido():

    if "id" not in session:
        return redirect("/")

    comida_id = request.form["comida"]
    cantidad = int(request.form["cantidad"])

    conexion = conectar()
    cursor = conexion.cursor()

    # Obtener datos de la comida
    cursor.execute("""
        SELECT * FROM comidas
        WHERE id=?
    """, (comida_id,))

    comida = cursor.fetchone()

    total = calcular_total(comida_id, cantidad)
    ticket = generar_ticket()

    # Guardar pedido
    cursor.execute("""
        INSERT INTO pedidos
        (cliente_id, ticket, total)
        VALUES (?, ?, ?)
    """, (
        session["id"],
        ticket,
        total
    ))

    pedido_id = cursor.lastrowid

    # Guardar detalle
    cursor.execute("""
        INSERT INTO detalle_pedido
        (pedido_id, comida_id, cantidad)
        VALUES (?, ?, ?)
    """, (
        pedido_id,
        comida_id,
        cantidad
    ))

    conexion.commit()
    conexion.close()

    return redirect("/inicio")

# ============================
# HISTORIAL DE PEDIDOS
# ============================

@app.route("/historial")
def historial():

    if "id" not in session:
        return redirect("/")

    conexion = conectar()

    pedidos = convertir_lista(
        conexion.execute("""
            SELECT
                pedidos.ticket,
                pedidos.estado,
                pedidos.total,
                pedidos.fecha,
                comidas.nombre,
                detalle_pedido.cantidad

            FROM pedidos

            JOIN detalle_pedido
                ON pedidos.id = detalle_pedido.pedido_id

            JOIN comidas
                ON comidas.id = detalle_pedido.comida_id

            WHERE pedidos.cliente_id=?

            ORDER BY pedidos.ticket DESC
        """, (session["id"],)).fetchall()
    )

    conexion.close()

    return render_template(
        "historial.html",
        pedidos=pedidos,
        nombre=session["nombre"]
    )

# ============================
# PANEL ADMINISTRADOR
# ============================

@app.route("/admin")
def admin():

    conexion = conectar()

    pedidos = convertir_lista(
        conexion.execute("""
            SELECT
                pedidos.id,
                pedidos.ticket,
                pedidos.estado,
                pedidos.total,
                pedidos.fecha,
                clientes.nombre AS cliente,
                comidas.nombre AS comida,
                detalle_pedido.cantidad

            FROM pedidos

            JOIN clientes
                ON clientes.id = pedidos.cliente_id

            JOIN detalle_pedido
                ON detalle_pedido.pedido_id = pedidos.id

            JOIN comidas
                ON comidas.id = detalle_pedido.comida_id

            ORDER BY pedidos.ticket ASC
        """).fetchall()
    )

    conexion.close()

    return render_template(
        "admin.html",
        pedidos=pedidos
    )
# ============================
# PREPARAR PEDIDO
# ============================

@app.route("/preparar/<int:id>")
def preparar(id):

    conexion = conectar()

    conexion.execute("""

        UPDATE pedidos

        SET estado='Preparando'

        WHERE id=?

    """, (id,))

    conexion.commit()

    conexion.close()

    return redirect("/admin")

# ============================
# ENTREGAR PEDIDO
# ============================

@app.route("/entregar/<int:id>")
def entregar(id):

    conexion = conectar()

    conexion.execute("""

        UPDATE pedidos

        SET estado='Entregado'

        WHERE id=?

    """, (id,))

    conexion.commit()

    conexion.close()

    return redirect("/admin")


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