# ⚡ RedElectricaCapture

> Complemento de QGIS para la **captura, documentación y gestión de redes eléctricas de distribución y transmisión**.

[![Licencia: GPL v2](https://img.shields.io/badge/Licencia-GPL%20v2-blue.svg)](https://www.gnu.org/licenses/old-licenses/gpl-2.0.html)
[![QGIS](https://img.shields.io/badge/QGIS-3.28%2B%20%7C%204.x-589632.svg)](https://qgis.org)
[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB.svg)](https://www.python.org)
[![PostGIS](https://img.shields.io/badge/PostgreSQL-PostGIS-336791.svg)](https://postgis.net)
[![PRs Welcome](https://img.shields.io/badge/PRs-bienvenidos-brightgreen.svg)](#-cómo-contribuir)

**RedElectricaCapture** es un complemento de QGIS de **código abierto y libre uso** para inventariar y gestionar los activos de una red eléctrica —nodos, tramos, equipos, postes y clientes— con contexto geográfico, cálculos eléctricos automáticos y reportería, sobre una base de datos PostgreSQL/PostGIS.

Es un proyecto **abierto a la colaboración**: si trabajas en distribución/transmisión eléctrica, GIS o desarrollo, tu aporte es bienvenido.

> 🖼️ *(Espacio para capturas de pantalla — se recomienda agregar 2-3 imágenes del plugin en acción aquí.)*

---

## ✨ Características

- 🔌 **Nodos de red** — captura de nodos con coordenadas geográficas, nivel de tensión y capacidad.
- 📏 **Tramos** — gestión de tramos con **cálculo automático de caída de tensión y pérdidas**.
- ⚙️ **Equipos eléctricos** — registro de transformadores, interruptores y otros equipos.
- 👥 **Clientes** — administración de clientes y puntos de conexión, con demanda contratada.
- 🏗️ **Infraestructura física** — control de postes y estructuras de soporte.
- 📊 **Reportería** — generación de reportes y análisis de la red.
- 🗺️ **Base de datos espacial** — integración con **PostgreSQL/PostGIS** como fuente de verdad.
- 🔐 **Multiusuario** — al residir en PostGIS, admite acceso concurrente y control por roles.

---

## 📋 Requisitos

| Componente | Versión |
|---|---|
| **QGIS** | 3.28 LTR o superior (probado en QGIS 4.2) |
| **Python** | 3.9+ (el que incluye QGIS) |
| **PostgreSQL** | 12 o superior |
| **PostGIS** | 3.x |

---

## 🚀 Instalación

### 1. Base de datos (PostgreSQL + PostGIS)

Crea la base y ejecuta los scripts **en este orden**:

```bash
# Crear la base de datos
createdb -U postgres red_electrica

# 1) Crear las tablas e índices
psql -U postgres -d red_electrica -f database/schema.sql

# 2) Crear las funciones y triggers
psql -U postgres -d red_electrica -f database/triggers.sql
```

> El `schema.sql` incluye `CREATE EXTENSION postgis;`. Verifica la instalación con `SELECT postgis_version();`.

### 2. Complemento en QGIS

1. Descarga este repositorio como ZIP (o clónalo).
2. En QGIS: **Complementos → Administrar e instalar complementos → Instalar a partir de ZIP**.
3. Selecciona el archivo y reinicia QGIS.

> Alternativa: copia la carpeta `RedElectricaCapture` en el directorio de complementos de tu perfil de QGIS y reactiva desde el administrador.

### 3. Configuración de la conexión

Abre el diálogo **Configuración** del complemento e ingresa los datos de conexión:
`host` (ej. `localhost`), `port` (`5432`), `database` (`red_electrica`), `user` y `password`.

---

## 🧭 Uso rápido

1. Configura la conexión a la base (paso 3).
2. Usa las herramientas de la barra del complemento para **capturar nodos**, **trazar tramos** y **registrar equipos, postes y clientes**.
3. Los **cálculos eléctricos** (caída de tensión, pérdidas) se actualizan automáticamente al guardar un tramo.
4. Genera **reportes** desde el diálogo correspondiente.

---

## 📂 Estructura del proyecto

```
RedElectricaCapture/
├── core/          # Lógica: gestión de capas, cálculos eléctricos
├── database/      # Conexión, modelos, schema.sql y triggers.sql
├── dialogs/       # Diálogos (nodos, tramos, equipos, clientes, postes, reportes)
├── ui/            # Archivos .ui de las interfaces
├── resources/     # Iconos y recursos
├── utils/         # Utilidades y validadores
├── plugin.py      # Clase principal del complemento
└── metadata.txt   # Metadatos del complemento
```

---

## 🗺️ Hoja de ruta

Ideas y mejoras previstas (¡las contribuciones son bienvenidas!):

- [ ] Iconografía completa del complemento.
- [ ] Simbología temática por estado / carga de la red.
- [ ] Exportación de reportes a PDF/Excel.
- [ ] Trazado de conectividad y análisis de continuidad.
- [ ] Compatibilidad afinada con PyQt6 / QGIS 4.x.
- [ ] Documentación de usuario extendida.

¿Tienes una idea? Abre un **Issue** con la etiqueta `enhancement`.

---

## 🤝 Cómo contribuir

¡Toda ayuda es bienvenida, desde reportar un error hasta enviar código o mejorar la documentación!

### Reportar errores o proponer mejoras
- Revisa primero los [Issues existentes](https://github.com/reyesluis4-png/RedElectricaCapture/issues).
- Si no existe, [abre un nuevo Issue](https://github.com/reyesluis4-png/RedElectricaCapture/issues/new) describiendo:
  el problema o la idea, los pasos para reproducirlo, y tu versión de **QGIS**, **PostgreSQL/PostGIS** y sistema operativo.

### Contribuir con código
1. Haz un **fork** del repositorio.
2. Crea una rama descriptiva:
   ```bash
   git checkout -b feature/mi-mejora
   ```
3. Realiza tus cambios y haz commit con un mensaje claro:
   ```bash
   git commit -m "Agrega exportación de reportes a PDF"
   ```
4. Sube tu rama y abre un **Pull Request** hacia `master`, explicando qué resuelve.

### Buenas prácticas
- Mantén el estilo del código existente (Python, PEP 8 en lo posible).
- Usa la capa de compatibilidad **`qgis.PyQt`** (no importes `PyQt5`/`PyQt6` directamente) para que funcione en QGIS 3 y 4.
- Prueba tus cambios en un QGIS real antes de enviar el PR.
- Un PR por funcionalidad: más fácil de revisar y fusionar.

Si es tu primera contribución a un proyecto open source, ¡no dudes en preguntar! Los Issues marcados como `good first issue` son un buen punto de partida.

---

## 📜 Licencia

Este proyecto se distribuye bajo la **Licencia Pública General de GNU v2.0 (GPL-2.0)**.
Eres libre de usar, estudiar, modificar y redistribuir el software bajo los términos de esta licencia. Consulta el archivo [`LICENSE`](LICENSE) para más detalles.

---

## 👤 Autor y contacto

**Luis Reyes** — creador y mantenedor.

- GitHub: [@reyesluis4-png](https://github.com/reyesluis4-png)
- ¿Preguntas o ideas? Abre un [Issue](https://github.com/reyesluis4-png/RedElectricaCapture/issues) o inicia una discusión.

---

## 🙏 Agradecimientos

- A la comunidad de **QGIS** y **PostGIS** por las herramientas de código abierto que hacen posible este proyecto.
- A todas las personas que contribuyan con ideas, reportes o código. ⭐ Si el proyecto te resulta útil, considera darle una estrella.
