# Generador de Usuarios y Contraseñas — ICATHI 4.0

Aplicación web para generar usuarios y contraseñas a partir de archivos Excel con listas de nombres de participantes, usando el mismo algoritmo del notebook original (`Usuario-Contraseña.ipynb`).

## Requisitos

- Python 3.10+
- Las dependencias listadas en `requirements.txt`

## Instalación

```powershell
cd "C:\Users\Héctor\Downloads\Usuario y contraseña"
pip install -r requirements.txt
```

## Uso

```powershell
python app.py
```

Abrir en el navegador: [http://127.0.0.1:8050](http://127.0.0.1:8050)

### Flujo

1. **Cargar archivo** — Arrastrar o hacer clic en el área de subida y seleccionar un archivo `.xlsx`
2. **Vista previa** — El sistema detecta automáticamente la columna de nombres y muestra una tabla con todos los participantes encontrados
3. **Generar** — Presionar el botón para crear el archivo con usuarios y contraseñas
4. **Descarga** — El archivo `Usuarios_y_Contrasenas.xlsx` se descarga automáticamente

## Formato de archivos compatibles

El sistema acepta cualquier archivo `.xlsx` que contenga una columna con nombres de personas. Detecta automáticamente:

- La fila del encabezado (busca palabras como *Nombre*, *Participante*, *Alumno*, *Completo*, etc.)
- La columna correcta aunque haya otras columnas adicionales
- Omite filas de título, notas, logos u otra información antes de la tabla

### Ejemplos soportados

| Archivo | Participantes |
|---|---|
| `Generar contraseña y usuario.xlsx` | 15 |
| `Usuarios.xlsx` | 15 |
| `3945_2023_CONCENTRADO DE Docentes Jorge Berganza.xlsx` | 15 |

## Algoritmo de generación

Para cada nombre completo se genera:

### Usuario

```
[2 primeras letras del 1er nombre][1ra letra del 2do][1ra letra del 3ro](minúsculas) + "-" + [4 primeras vocales mapeadas]
```

### Contraseña

```
[2 primeras letras del 1er nombre][1ra letra del 2do][1ra letra del 3ro](con mayúscula inicial) + "-" + [4 últimas vocales mapeadas]
```

### Mapeo de vocales

| Vocal | Número |
|-------|--------|
| a, á  | 4 |
| e, é  | 3 |
| i, í  | 1 |
| o, ó  | 0 |
| u, ú  | 9 |

Si el nombre tiene menos de 8 vocales, se rellenan con `0`.

### Ejemplo

```
Nombre:      Beltrán Garza Mónica
Usuario:     begm-3444
Contraseña:  Begm-0140
```

## Estructura del proyecto

```
📁 Usuario y contraseña/
├── app.py              # Aplicación Dash — layout, callbacks, lógica
├── requirements.txt    # Dependencias
├── README.md           # Este archivo
├── styles/
│   └── app.css         # Estilos ICATHI 4.0 (Nunito, azul/coral/rosa)
├── Generar contraseña y usuario.xlsx   # Archivo de entrada simple
├── Usuarios.xlsx                       # Archivo de entrada con cabeceras
├── 3945_2023_CONCENTRADO de Docentes... # Archivo de entrada multihoja
└── Usuario-Contraseña.ipynb            # Notebook original
```

## Notas técnicas

- Framework: **Dash 2.12+** con Python puro (sin JavaScript, sin frameworks frontend)
- Motor de Excel: **openpyxl**
- Normalización de caracteres: **unidecode** (elimina acentos para usuarios/contraseñas)
- La subida de archivos usa un manejador de clics en JavaScript para garantizar compatibilidad entre navegadores
- El archivo generado tiene 3 columnas: `Nombre completo`, `Usuario`, `Contraseña`

## Despliegue en Render.com

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy)

### Manual

1. Ir a [Render.com](https://render.com) e iniciar sesión con GitHub
2. Crear un **Web Service** y conectar el repositorio `generador-usuarios-contrasenas-dash`
3. Configurar:
   - **Runtime**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app.server`
4. Crear el servicio

O desplegar automáticamente usando el archivo `render.yaml` incluido en el repositorio.

## Repositorio

[https://github.com/HectorPalomares1905/generador-usuarios-contrasenas-dash](https://github.com/HectorPalomares1905/generador-usuarios-contrasenas-dash)
