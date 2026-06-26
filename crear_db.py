import sqlite3

# Crear o conectar a la base de datos
conexion = sqlite3.connect("pedidos.db")
cursor = conexion.cursor()

# ============================
# TABLA CLIENTES
# ============================
cursor.execute("""
CREATE TABLE IF NOT EXISTS clientes(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    usuario TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
)
""")

# ============================
# TABLA COMIDAS
# ============================
cursor.execute("""
CREATE TABLE IF NOT EXISTS comidas(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    descripcion TEXT,
    precio REAL NOT NULL,
    imagen TEXT
)
""")

# ============================
# TABLA PEDIDOS
# ============================
cursor.execute("""
CREATE TABLE IF NOT EXISTS pedidos(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cliente_id INTEGER,
    ticket INTEGER,
    total REAL,
    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    estado TEXT DEFAULT 'En espera',

    FOREIGN KEY(cliente_id)
    REFERENCES clientes(id)
)
""")

# ============================
# TABLA DETALLE PEDIDOS
# ============================
cursor.execute("""
CREATE TABLE IF NOT EXISTS detalle_pedido(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pedido_id INTEGER,
    comida_id INTEGER,
    cantidad INTEGER,

    FOREIGN KEY(pedido_id)
    REFERENCES pedidos(id),

    FOREIGN KEY(comida_id)
    REFERENCES comidas(id)
)
""")
cursor.execute("SELECT COUNT(*) FROM comidas")

if cursor.fetchone()[0] == 0:

    comidas = [

        ("Pizza Familiar",
         "Pizza de pepperoni con queso",
         35.00,
         "pizza.jpg"),

        ("Hamburguesa",
         "Hamburguesa con papas",
         20.00,
         "hamburguesa.jpg"),

        ("Pollo Broaster",
         "Pollo con papas fritas",
         28.00,
         "pollo.jpg"),

        ("Salchipapa",
         "Salchicha con papas",
         18.00,
         "salchipapa.jpg"),

        ("Chaufa Especial",
         "Arroz chaufa con pollo",
         22.00,
         "chaufa.jpg"),

        ("Lomo Saltado",
         "Lomo saltado tradicional",
         30.00,
         "lomo.jpg")

    ]

    cursor.executemany("""
    INSERT INTO comidas(nombre,descripcion,precio,imagen)
    VALUES(?,?,?,?)
    """, comidas)
    conexion.commit()
conexion.close()

print("===================================")
print("Base de datos creada correctamente")
print("Archivo generado: pedidos.db")
print("===================================")