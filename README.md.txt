# 🎮 GameDex

Aplicación de escritorio para gestionar tu colección de videojuegos, desarrollada con **Python**, **PySide6** (Qt for Python) y **SQLite**. Proyecto del módulo de Diseño de Interfaces del ciclo DAM.

## ✨ Funcionalidades

- **Catálogo visual** con tarjetas que muestran carátula, título, género, plataforma, año y puntuación en estrellas.
- **Búsqueda en tiempo real** por título.
- **Filtros** por género y plataforma.
- **Alta, edición y eliminación** de videojuegos (CRUD completo) con confirmación de borrado.
- **Validación de formularios** (título obligatorio, máximo 80 caracteres).
- **Estadísticas** con gráficos de barras de juegos por plataforma y por género.
- **Tema oscuro de alto contraste**, pensado para mejorar la usabilidad y la accesibilidad.
- La base de datos se crea automáticamente al primer arranque con 5 juegos de ejemplo.

## 🛠️ Tecnologías

- Python 3
- PySide6 (Qt Widgets, QtUiTools y QtCharts)
- Qt Designer (interfaces `.ui`)
- SQLite

## 📁 Estructura

```
GameDex/
├── main.py              # Ventana principal y formulario de alta/edición
├── database.py          # Acceso a datos y operaciones CRUD (SQLite)
├── stats.py             # Ventana de estadísticas y gráficos
├── components/
│   └── game_card.py     # Componente tarjeta de videojuego
├── ui/                  # Interfaces creadas con Qt Designer
├── resources/images/    # Carátulas de los juegos
├── docs/capturas/       # Capturas de pantalla de la aplicación
├── gamedex.db           # Base de datos SQLite
└── requirements.txt
```

## 🚀 Instalación y uso

```bash
git clone https://github.com/<tu-usuario>/GameDex.git
cd GameDex
pip install -r requirements.txt
python main.py
```

## 📸 Capturas

| Ventana principal | Filtros | Estadísticas |
|---|---|---|
| ![Principal](docs/capturas/01_ventana_principal.png) | ![Filtro](docs/capturas/04_filtro_genero.png) | ![Stats](docs/capturas/14_estadisticas.png) |
