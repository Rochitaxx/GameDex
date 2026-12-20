
import os
import sys

from PySide6.QtWidgets import (
    QApplication, QDialog, QLabel, QMessageBox, QVBoxLayout, QWidget
)
from PySide6.QtCore import Qt
from PySide6.QtUiTools import QUiLoader

import database
from components.game_card import GameCard
from stats import StatsWindow

# Ruta base del proyecto (para cargar .ui con rutas relativas)
RUTA_BASE = os.path.dirname(os.path.abspath(__file__))

# Estilo oscuro: fondo negro y alto contraste (usabilidad y accesibilidad)
ESTILO = """
* { background-color: #000000; color: #FFFFFF; font-size: 14px; }
QLabel#etiquetaTitulo { font-size: 28px; font-weight: bold; color: #4FC3F7; }
QLabel#etiquetaSubtitulo { color: #9E9E9E; font-size: 13px; }
QLabel#etiquetaContador { color: #4FC3F7; }
QLineEdit, QComboBox, QSpinBox {
    background-color: #1E1E1E; border: 1px solid #444444;
    border-radius: 4px; padding: 6px;
}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus { border: 1px solid #4FC3F7; }
QPushButton {
    background-color: #1E1E1E; color: #FFFFFF;
    border: 1px solid #4FC3F7; border-radius: 4px; padding: 6px 14px;
}
QPushButton:hover { background-color: #4FC3F7; color: #000000; }
QPushButton#botonEliminar { border-color: #E53935; }
QPushButton#botonEliminar:hover { background-color: #E53935; }
QPushButton#botonEditar { border-color: #FFB74D; }
QPushButton#botonEditar:hover { background-color: #FFB74D; color: #000000; }
QMenu { background-color: #111111; border: 1px solid #444444; }
QMenuBar::item:selected, QMenu::item:selected { background-color: #4FC3F7; color: #000000; }
QFrame#gameCard {
    background-color: #0D0D0D; border: 1px solid #333333;
    border-radius: 8px; margin: 3px;
}
QLabel#cardTitulo { font-size: 16px; font-weight: bold; }
QLabel#cardDatos { color: #B0BEC5; }
QLabel#cardEstrellas { color: #FFD54F; font-size: 16px; }
QLabel#cardCaratula {
    background-color: #111111; border: 1px solid #333333; border-radius: 4px;
}
QLabel#etiquetaTituloStats { font-size: 24px; font-weight: bold; color: #4FC3F7; }
QLabel#etiquetaTotal { color: #9E9E9E; font-size: 13px; }
QLabel#etiquetaPlataformas, QLabel#etiquetaGeneros {
    font-size: 15px; font-weight: bold; color: #4FC3F7;
}
QScrollArea { border: none; }
QScrollBar:vertical { background: #111111; width: 10px; }
QScrollBar::handle:vertical { background: #4FC3F7; border-radius: 5px; }
QStatusBar { color: #4FC3F7; }
"""


def cargar_ui(nombre):
    """Carga un archivo .ui creado con Qt Designer."""
    ruta = os.path.join(RUTA_BASE, "ui", nombre)
    return QUiLoader().load(ruta)


class GameForm(QDialog):
    """Dialogo de alta y edicion de videojuegos (RF05, RF06, RF11)."""

    def __init__(self, juego=None):
        super().__init__()
        self.ui = cargar_ui("game_form.ui")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.ui)

        # Opciones fijas y sencillas para los combos
        self.ui.campoGenero.addItems(
            ["Accion", "Aventura", "Deportes", "Rol", "Plataformas", "Sandbox",
             "Estrategia", "Carreras", "Terror", "Puzles", "Otro"])
        self.ui.campoPlataforma.addItems(
            ["PC", "PlayStation", "Xbox", "Switch", "Movil", "Otra"])

        self.juego = juego  # Si viene un juego, es edicion
        if juego:
            self.ui.setWindowTitle("Editar videojuego")
            self.ui.campoTitulo.setText(juego["titulo"])
            self.ui.campoGenero.setCurrentText(juego["genero"])
            self.ui.campoPlataforma.setCurrentText(juego["plataforma"])
            self.ui.campoAnio.setValue(juego["anio"])
            self.ui.campoPuntuacion.setValue(juego["puntuacion"])

        self.ui.botones.accepted.connect(self.aceptar)
        self.ui.botones.rejected.connect(self.reject)

    def aceptar(self):
        """Valida los campos y cierra el dialogo si todo es correcto (RF11)."""
        titulo = self.ui.campoTitulo.text().strip()
        if titulo == "":
            QMessageBox.warning(
                self, "Campo obligatorio",
                "El titulo es obligatorio.\nPor favor, escribe un titulo para el juego.")
            return
        if len(titulo) > 80:
            QMessageBox.warning(
                self, "Titulo demasiado largo",
                "El titulo no puede tener mas de 80 caracteres.")
            return
        self.datos = (titulo,
                      self.ui.campoGenero.currentText(),
                      self.ui.campoPlataforma.currentText(),
                      self.ui.campoAnio.value(),
                      self.ui.campoPuntuacion.value())
        self.accept()


class MainWindow:
    """Ventana principal con el catalogo de videojuegos (RF01, RF02)."""

    def __init__(self):
        self.ui = cargar_ui("main_window.ui")

        # Conexiones de la interfaz
        self.ui.campoBuscar.textChanged.connect(self.refrescar_catalogo)   # RF03
        self.ui.comboGenero.currentIndexChanged.connect(self.refrescar_catalogo)  # RF04
        self.ui.comboPlataforma.currentIndexChanged.connect(self.refrescar_catalogo)
        self.ui.botonAnadir.clicked.connect(self.abrir_formulario_alta)    # RF05
        self.ui.botonEstadisticas.clicked.connect(self.abrir_estadisticas)
        self.ui.accionAnadir.triggered.connect(self.abrir_formulario_alta)
        self.ui.accionEstadisticas.triggered.connect(self.abrir_estadisticas)
        self.ui.accionSalir.triggered.connect(self.ui.close)
        self.ui.accionAcerca.triggered.connect(self.mostrar_acerca)

        self.refrescar_filtros()
        self.refrescar_catalogo()

    # --------------------- Catalogo y filtros ---------------------

    def refrescar_filtros(self):
        """Rellena los combos de genero y plataforma con los datos de la BD."""
        self.ui.comboGenero.blockSignals(True)
        self.ui.comboPlataforma.blockSignals(True)
        self.ui.comboGenero.clear()
        self.ui.comboPlataforma.clear()
        self.ui.comboGenero.addItem("Todos")
        self.ui.comboPlataforma.addItem("Todas")
        self.ui.comboGenero.addItems(database.generos_disponibles())
        self.ui.comboPlataforma.addItems(database.plataformas_disponibles())
        self.ui.comboGenero.blockSignals(False)
        self.ui.comboPlataforma.blockSignals(False)

    def refrescar_catalogo(self):
        """Vuelve a pintar las tarjetas con la busqueda y filtros activos."""
        # Limpiar tarjetas anteriores
        while self.ui.layoutCatalogo.count():
            item = self.ui.layoutCatalogo.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Buscar en tiempo real y filtrar (RF03, RF04)
        genero = "" if self.ui.comboGenero.currentText() == "Todos" \
            else self.ui.comboGenero.currentText()
        plataforma = "" if self.ui.comboPlataforma.currentText() == "Todas" \
            else self.ui.comboPlataforma.currentText()
        juegos = database.buscar(self.ui.campoBuscar.text().strip(),
                                 genero, plataforma)

        # Crear una tarjeta (componente propio) por cada juego
        for juego in juegos:
            tarjeta = GameCard(juego)
            tarjeta.senal_editar.connect(self.abrir_formulario_edicion)
            tarjeta.senal_eliminar.connect(self.pedir_confirmacion_borrado)
            self.ui.layoutCatalogo.addWidget(tarjeta)

        if not juegos:
            # Mensaje claro cuando no hay resultados (RF12)
            vacio = QLabel("No hay juegos que coincidan con la busqueda.")
            vacio.setAlignment(Qt.AlignCenter)
            vacio.setStyleSheet("color: #9E9E9E; font-size: 16px; padding: 30px;")
            self.ui.layoutCatalogo.addWidget(vacio)
        self.ui.layoutCatalogo.addStretch()

        self.ui.etiquetaContador.setText(f"{len(juegos)} juegos en la coleccion")
        self.ui.statusbar.showMessage(
            f"{len(juegos)} juego(s) mostrados", 5000)

    # --------------------- Alta, edicion y borrado ---------------------

    def abrir_formulario_alta(self):
        """Abre el formulario vacio para anadir un juego (RF05)."""
        formulario = GameForm()
        if formulario.exec() == QDialog.Accepted:
            database.insertar(*formulario.datos)
            QMessageBox.information(
                self.ui, "Juego anadido",
                f"El juego '{formulario.datos[0]}' se ha guardado correctamente.")
            self.refrescar_filtros()
            self.refrescar_catalogo()

    def abrir_formulario_edicion(self, id_juego):
        """Abre el formulario con los datos del juego (RF06)."""
        juego = database.obtener_por_id(id_juego)
        if juego is None:
            return
        formulario = GameForm(juego)
        if formulario.exec() == QDialog.Accepted:
            database.actualizar(id_juego, *formulario.datos)
            QMessageBox.information(
                self.ui, "Juego actualizado",
                f"El juego '{formulario.datos[0]}' se ha actualizado correctamente.")
            self.refrescar_filtros()
            self.refrescar_catalogo()

    def pedir_confirmacion_borrado(self, id_juego):
        """Pide confirmacion con dialogo modal antes de borrar (RF08)."""
        juego = database.obtener_por_id(id_juego)
        if juego is None:
            return
        respuesta = QMessageBox.question(
            self.ui, "Confirmar borrado",
            f"¿Seguro que quieres eliminar '{juego['titulo']}'?\n"
            "Esta accion no se puede deshacer.",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if respuesta == QMessageBox.Yes:
            database.eliminar(id_juego)
            QMessageBox.information(
                self.ui, "Juego eliminado",
                f"El juego '{juego['titulo']}' ha sido eliminado.")
            self.refrescar_filtros()
            self.refrescar_catalogo()

    def mostrar_acerca(self):
        QMessageBox.about(
            self.ui, "Acerca de GameDex",
            "GameDex - Biblioteca de videojuegos\n\n"
            "Proyecto del modulo Diseno de Interfaces (2.º DAM)\n"
            "Tecnologias: Python, PySide6, Qt Designer y SQLite\n\n"
            "Autores: Ruben Rocha y Diego Diaz")

    def abrir_estadisticas(self):
        """Abre la ventana de estadisticas basicas de la coleccion."""
        ventana_stats = StatsWindow()
        ventana_stats.exec()


def main():
    """Arranca la aplicacion: crea la BD y muestra la ventana (RF09, RF10)."""
    database.inicializar()          # Crear tablas y datos de ejemplo
    app = QApplication(sys.argv)
    app.setStyleSheet(ESTILO)       # Tema oscuro (fondo negro)
    ventana = MainWindow()
    ventana.ui.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
