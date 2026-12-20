# -*- coding: utf-8 -*-
"""
components/game_card.py - Componente visual propio y reutilizable.
GameCard hereda de QFrame y muestra la caratula oficial del videojuego,
su titulo, genero, plataforma, anio y puntuacion con estrellas.
Autores: Ruben Rocha y Diego Diaz
"""
import os

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout

# Carpeta de imagenes relativa a la raiz del proyecto
RUTA_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORTADA_GENERICA = "portada_generica.png"

# Tamano de la caratula dentro de la tarjeta
ANCHO_CARATULA = 112
ALTO_CARATULA = 150


class GameCard(QFrame):
    """Tarjeta de videojuego reutilizable (componente propio)."""

    # Senales que avisan a la ventana principal
    senal_editar = Signal(int)    # Se emite con el id del juego
    senal_eliminar = Signal(int)  # Se emite con el id del juego

    def __init__(self, juego):
        """
        Recibe una fila de la base de datos con:
        id, titulo, genero, plataforma, anio, puntuacion y caratula.
        """
        super().__init__()
        self.juego = juego
        self.setMinimumHeight(172)
        self.crear_contenido()

    def cargar_caratula(self):
        """Devuelve la caratula del juego escalada al tamano de la tarjeta.
        Si el juego no tiene caratula, usa la portada generica."""
        nombre = self.juego["caratula"] if "caratula" in self.juego.keys() else None
        ruta = os.path.join(RUTA_BASE, "resources", "images", nombre) if nombre else None
        if not ruta or not os.path.exists(ruta):
            ruta = os.path.join(RUTA_BASE, "resources", "images", PORTADA_GENERICA)
        pixmap = QPixmap(ruta)
        return pixmap.scaled(ANCHO_CARATULA, ALTO_CARATULA,
                             Qt.KeepAspectRatio, Qt.SmoothTransformation)

    def crear_contenido(self):
        """Crea la caratula, las etiquetas y los botones de la tarjeta."""
        # Estructura: [caratula] | [informacion]
        layout_raiz = QHBoxLayout(self)
        layout_raiz.setContentsMargins(10, 10, 10, 10)
        layout_raiz.setSpacing(14)

        # --- Caratula oficial del juego ---
        etiqueta_caratula = QLabel()
        etiqueta_caratula.setObjectName("cardCaratula")
        etiqueta_caratula.setFixedSize(ANCHO_CARATULA, ALTO_CARATULA)
        etiqueta_caratula.setAlignment(Qt.AlignCenter)
        etiqueta_caratula.setPixmap(self.cargar_caratula())
        layout_raiz.addWidget(etiqueta_caratula)

        # --- Informacion del juego ---
        layout_info = QVBoxLayout()
        layout_info.setSpacing(4)

        # Fila 1: titulo del juego y puntuacion con estrellas
        fila1 = QHBoxLayout()
        etiqueta_titulo = QLabel(self.juego["titulo"])
        etiqueta_titulo.setObjectName("cardTitulo")
        fila1.addWidget(etiqueta_titulo)
        fila1.addStretch()
        estrellas = "★" * self.juego["puntuacion"] + "☆" * (5 - self.juego["puntuacion"])
        etiqueta_estrellas = QLabel(estrellas)
        etiqueta_estrellas.setObjectName("cardEstrellas")
        fila1.addWidget(etiqueta_estrellas)
        layout_info.addLayout(fila1)

        # Fila 2: etiquetas de genero, plataforma y anio
        fila2 = QHBoxLayout()
        etiqueta_datos = QLabel(
            f"{self.juego['genero']}  |  {self.juego['plataforma']}  |  {self.juego['anio']}")
        etiqueta_datos.setObjectName("cardDatos")
        fila2.addWidget(etiqueta_datos)
        fila2.addStretch()
        layout_info.addLayout(fila2)
        layout_info.addStretch()

        # Fila 3: botones de editar y eliminar
        fila3 = QHBoxLayout()
        fila3.addStretch()
        boton_editar = QPushButton("Editar")
        boton_editar.setObjectName("botonEditar")
        boton_eliminar = QPushButton("Eliminar")
        boton_eliminar.setObjectName("botonEliminar")
        boton_editar.clicked.connect(lambda: self.senal_editar.emit(self.juego["id"]))
        boton_eliminar.clicked.connect(lambda: self.senal_eliminar.emit(self.juego["id"]))
        fila3.addWidget(boton_editar)
        fila3.addWidget(boton_eliminar)
        layout_info.addLayout(fila3)

        layout_raiz.addLayout(layout_info, stretch=1)
