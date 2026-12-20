
import sqlite3
import os

# Ruta del archivo de base de datos (ruta relativa, junto al proyecto)
RUTA_BD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gamedex.db")

# Portada que se usa cuando un juego nuevo no tiene caratula propia
PORTADA_GENERICA = "portada_generica.png"


def conectar():
    """Abre la conexión con la base de datos."""
    conexion = sqlite3.connect(RUTA_BD)
    conexion.row_factory = sqlite3.Row  # Para acceder a las columnas por nombre
    return conexion


def crear_tablas():
    """Crea las tablas automáticamente si no existen (RF09)."""
    conexion = conectar()
    conexion.execute("""
        CREATE TABLE IF NOT EXISTS videojuegos (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo      TEXT NOT NULL,
            genero      TEXT,
            plataforma  TEXT,
            anio        INTEGER,
            puntuacion  INTEGER,
            caratula    TEXT
        )
    """)
    conexion.commit()
    conexion.close()


def insertar_inicial():
    """Inserta 5 juegos de ejemplo la primera vez que se crea la base.
    Cada juego guarda el nombre de archivo de su caratula oficial,
    que esta en la carpeta resources/images/."""
    if len(listar_todos()) == 0:
        juegos = [
            ("The Legend of Zelda: Breath of the Wild", "Aventura", "Switch",
             2017, 5, "zelda_botw.jpg"),
            ("Elden Ring", "Rol", "PC", 2022, 5, "elden_ring.jpg"),
            ("Hollow Knight", "Plataformas", "PC", 2017, 4, "hollow_knight.jpg"),
            ("God of War", "Accion", "PlayStation", 2018, 5, "god_of_war.jpg"),
            ("Minecraft", "Sandbox", "PC", 2011, 4, "minecraft.jpg"),
        ]
        conexion = conectar()
        conexion.executemany(
            "INSERT INTO videojuegos (titulo, genero, plataforma, anio, "
            "puntuacion, caratula) VALUES (?, ?, ?, ?, ?, ?)", juegos)
        conexion.commit()
        conexion.close()


def inicializar():
    """Prepara la base de datos al arrancar la aplicación."""
    crear_tablas()
    insertar_inicial()


# ------------------- Operaciones CRUD (RF05, RF06, RF07) -------------------

def listar_todos():
    """Devuelve todos los videojuegos (RF02)."""
    conexion = conectar()
    filas = conexion.execute("SELECT * FROM videojuegos ORDER BY titulo").fetchall()
    conexion.close()
    return filas


def buscar(texto, genero, plataforma):
    """Búsqueda en tiempo real + filtros por género y plataforma (RF03, RF04)."""
    conexion = conectar()
    consulta = ("SELECT * FROM videojuegos WHERE titulo LIKE ? "
                "AND genero LIKE ? AND plataforma LIKE ? ORDER BY titulo")
    filas = conexion.execute(
        consulta,
        ("%" + texto + "%", "%" + genero + "%", "%" + plataforma + "%")).fetchall()
    conexion.close()
    return filas


def obtener_por_id(id_juego):
    """Devuelve un videojuego concreto por su id."""
    conexion = conectar()
    fila = conexion.execute(
        "SELECT * FROM videojuegos WHERE id = ?", (id_juego,)).fetchone()
    conexion.close()
    return fila


def insertar(titulo, genero, plataforma, anio, puntuacion,
             caratula=PORTADA_GENERICA):
    """Añade un videojuego nuevo (RF05). Si no se indica caratula,
    se usa la portada generica."""
    conexion = conectar()
    conexion.execute(
        "INSERT INTO videojuegos (titulo, genero, plataforma, anio, "
        "puntuacion, caratula) VALUES (?, ?, ?, ?, ?, ?)",
        (titulo, genero, plataforma, anio, puntuacion, caratula))
    conexion.commit()
    conexion.close()


def actualizar(id_juego, titulo, genero, plataforma, anio, puntuacion):
    """Modifica un videojuego existente (RF06)."""
    conexion = conectar()
    conexion.execute(
        "UPDATE videojuegos SET titulo = ?, genero = ?, plataforma = ?, "
        "anio = ?, puntuacion = ? WHERE id = ?",
        (titulo, genero, plataforma, anio, puntuacion, id_juego))
    conexion.commit()
    conexion.close()


def eliminar(id_juego):
    """Borra un videojuego (RF07)."""
    conexion = conectar()
    conexion.execute("DELETE FROM videojuegos WHERE id = ?", (id_juego,))
    conexion.commit()
    conexion.close()


def generos_disponibles():
    """Lista de géneros distintos (para el filtro)."""
    conexion = conectar()
    filas = conexion.execute(
        "SELECT DISTINCT genero FROM videojuegos ORDER BY genero").fetchall()
    conexion.close()
    return [fila["genero"] for fila in filas]


def plataformas_disponibles():
    """Lista de plataformas distintas (para el filtro)."""
    conexion = conectar()
    filas = conexion.execute(
        "SELECT DISTINCT plataforma FROM videojuegos ORDER BY plataforma").fetchall()
    conexion.close()
    return [fila["plataforma"] for fila in filas]


def contar_por(campo):
    """Cuenta cuantos juegos hay por cada valor de un campo.
    Solo se permite pasar 'plataforma' o 'genero'.
    Devuelve una lista de pares (nombre, cantidad)."""
    if campo not in ("plataforma", "genero"):
        raise ValueError("Solo se permite 'plataforma' o 'genero'")
    conexion = conectar()
    filas = conexion.execute(
        f"SELECT {campo}, COUNT(*) AS total FROM videojuegos "
        f"GROUP BY {campo} ORDER BY total DESC, {campo}").fetchall()
    conexion.close()
    return [(fila[campo], fila["total"]) for fila in filas]
