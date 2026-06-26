import sqlite3

# Crear o conectar a la base de datos
conexion = sqlite3.connect("cristian.db")
cursor = conexion.cursor()

# ============================
# TABLA USUARIOS
# ============================

cursor.execute("""
CREATE TABLE IF NOT EXISTS usuarios(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    usuario TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
)
""")

# ============================
# TABLA SERVIDOR
# ============================

cursor.execute("""
CREATE TABLE IF NOT EXISTS servidor(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    hora TEXT NOT NULL
)
""")

# ============================
# TABLA EQUIPOS
# ============================

cursor.execute("""
CREATE TABLE IF NOT EXISTS equipos(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    hora_local TEXT NOT NULL
)
""")

# ============================
# TABLA SINCRONIZACIONES
# ============================

cursor.execute("""
CREATE TABLE IF NOT EXISTS sincronizaciones(
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    equipo_id INTEGER,

    hora_anterior TEXT,

    hora_servidor TEXT,

    hora_sincronizada TEXT,

    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(equipo_id)
    REFERENCES equipos(id)
)
""")

# ============================
# INSERTAR USUARIO ADMIN
# ============================

cursor.execute("SELECT COUNT(*) FROM usuarios")

if cursor.fetchone()[0] == 0:

    cursor.execute("""

    INSERT INTO usuarios
    (nombre,usuario,password)

    VALUES

    ('Administrador','admin','123456')

    """)

# ============================
# INSERTAR HORA SERVIDOR
# ============================

cursor.execute("SELECT COUNT(*) FROM servidor")

if cursor.fetchone()[0] == 0:

    cursor.execute("""

    INSERT INTO servidor(hora)

    VALUES('12:00:00')

    """)

# ============================
# INSERTAR EQUIPOS
# ============================

cursor.execute("SELECT COUNT(*) FROM equipos")

if cursor.fetchone()[0] == 0:

    equipos = [

        ("PC-01","11:58:10"),

        ("PC-02","11:59:25"),

        ("PC-03","12:01:42"),

        ("PC-04","11:57:33")

    ]

    cursor.executemany("""

    INSERT INTO equipos
    (nombre,hora_local)

    VALUES(?,?)

    """, equipos)

conexion.commit()

conexion.close()

print("===================================")
print("Base de datos creada correctamente")
print("Archivo generado: cristian.db")
print("===================================")