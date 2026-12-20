
import os

from PySide6.QtCharts import (QBarCategoryAxis, QBarSeries, QBarSet,
                              QChart, QChartView, QValueAxis)
from PySide6.QtCore import Qt
from PySide6.QtGui import QBrush, QColor, QPainter
from PySide6.QtWidgets import QDialog, QVBoxLayout
from PySide6.QtUiTools import QUiLoader

import database

# Ruta base del proyecto (para cargar el archivo .ui)
RUTA_BASE = os.path.dirname(os.path.abspath(__file__))


def cargar_ui(nombre):
    """Carga un archivo .ui creado con Qt Designer."""
    return QUiLoader().load(os.path.join(RUTA_BASE, "ui", nombre))


def crear_grafico(datos, nombre_serie):
    """Crea un grafico de barras sencillo y oscuro.
    datos es una lista de pares (nombre, cantidad)."""
    # Barras: una barra por cada valor, con su numero visible encima
    barras = QBarSet(nombre_serie)
    barras.setBrush(QColor("#4FC3F7"))       # color cian como el resto de la app
    barras.setLabelColor(QColor("#FFFFFF"))

    categorias = []
    for nombre, cantidad in datos:
        barras.append(cantidad)
        categorias.append(nombre)

    serie = QBarSeries()
    serie.append(barras)
    serie.setLabelsVisible(True)              # muestra la cantidad sobre cada barra

    grafico = QChart()
    grafico.addSeries(serie)
    grafico.legend().hide()
    grafico.setTheme(QChart.ChartThemeDark)               # texto claro sobre oscuro
    grafico.setBackgroundBrush(QBrush(QColor("#000000")))  # fondo negro como la app

    # Eje X: los nombres (plataformas o generos)
    eje_x = QBarCategoryAxis()
    eje_x.append(categorias)
    # Eje Y: numeros enteros (cantidad de juegos)
    maximo = max(cantidad for _, cantidad in datos)
    eje_y = QValueAxis()
    eje_y.setRange(0, maximo + 1)
    eje_y.setTickInterval(1)
    eje_y.setLabelFormat("%d")

    grafico.addAxis(eje_x, Qt.AlignBottom)
    grafico.addAxis(eje_y, Qt.AlignLeft)
    serie.attachAxis(eje_x)
    serie.attachAxis(eje_y)

    vista = QChartView(grafico)
    vista.setRenderHint(QPainter.Antialiasing)
    return vista


class StatsWindow(QDialog):
    """Ventana que muestra las estadisticas basicas de la coleccion."""

    def __init__(self):
        super().__init__()
        self.ui = cargar_ui("stats_window.ui")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.ui)

        # Texto con el total de juegos guardados
        total = len(database.listar_todos())
        self.ui.etiquetaTotal.setText(f"{total} juegos en la coleccion")

        # Grafico 1: cuantos juegos hay por plataforma (ej. PC = 3)
        self.ui.layoutGraficoPlataformas.addWidget(
            crear_grafico(database.contar_por("plataforma"), "Plataformas"))
        # Grafico 2: cuantos juegos hay por genero o estilo de juego
        self.ui.layoutGraficoGeneros.addWidget(
            crear_grafico(database.contar_por("genero"), "Generos"))

        # Boton cerrar
        self.ui.botones.rejected.connect(self.reject)
