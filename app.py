import dash
from dash import dcc, html, Input, Output, State, no_update, callback, clientside_callback
import pandas as pd
import numpy as np
import io
import re
import base64
from unidecode import unidecode

app = dash.Dash(__name__, assets_folder="styles", title="Generador de Usuarios y Contraseñas")
app._favicon = None

app.layout = html.Div([
    html.Header(className="header", children=[
        html.Div(className="header-content", children=[
            html.Div(className="header-left", children=[
                html.Span("Instituto de Capacitación del Estado de Hidalgo"),
            ]),
            html.Div(className="header-center", children=[
                html.H1("Generador de Usuarios y Contraseñas"),
            ]),
            html.Div(className="header-right"),
        ]),
    ]),
    html.Main(className="content", children=[
        html.Div(className="card", children=[
            html.H2("Cargar archivo", className="card-title"),
            html.P(
                "Sube un archivo Excel (.xlsx) con los nombres de los participantes. "
                "El sistema detectará automáticamente la columna con los nombres y generará "
                "usuario y contraseña para cada persona.",
                className="card-subtitle"
            ),
            html.Div(className="info-box", children=[
                html.Strong("Formatos compatibles: "),
                "Archivos similares a los ejemplos de la carpeta — con o sin filas de título, "
                "columnas adicionales, y la tabla de nombres comenzando en cualquier fila.",
            ]),
            dcc.Upload(
                id="upload-data",
                className="upload-area",
                children=[
                    html.Span("📂", className="upload-icon"),
                    html.H3("Arrastra tu archivo aquí o haz clic para seleccionar"),
                    html.P("Solo archivos .xlsx"),
                ],
                multiple=False,
                accept=".xlsx",
            ),
            html.Div(id="status-msg"),
            html.Div(id="table-container", className="table-container"),
            html.Button(
                "Generar archivo con usuarios y contraseñas",
                id="btn-generar",
                className="btn-primary",
                n_clicks=0,
                disabled=True,
                style={"display": "none"},
            ),
            html.Div(id="download-area"),
            dcc.Store(id="parsed-data", data=None),
            dcc.Download(id="download-xlsx"),
        ]),
    ]),
    html.Script("""
        document.addEventListener('click', function(ev) {
            var el = ev.target;
            while (el) {
                if (el.id === 'upload-data') {
                    var inp = el.querySelector('input[type="file"]');
                    if (inp) { inp.click(); }
                    return;
                }
                el = el.parentElement;
            }
        });
    """),
])


def detectar_columna_nombres(df: pd.DataFrame) -> tuple:
    keywords = [
        "nombre", "participante", "alumno", "completo", "name",
        "estudiante", "docente", "instructor", "alumna",
    ]
    best = None
    best_score = 0

    for col in df.columns:
        for i in df.index:
            val = str(df.at[i, col]).strip().lower()
            if not val or val in ("nan", "nat", ""):
                continue
            score = 0
            for kw in keywords:
                if kw in val:
                    score += 10
            if score > 0 and len(val) < 80:
                total_words = len(val.split())
                score += total_words
            if score > best_score:
                best_score = score
                best = (col, i)

    if best and best_score >= 5:
        col, hdr_row = best
        return col, hdr_row, hdr_row + 1

    return None


def extraer_nombres(df: pd.DataFrame) -> list:
    result = detectar_columna_nombres(df)
    if result is None:
        return []
    col, _, start_row = result
    names = []
    for i in range(start_row, len(df)):
        val = df.at[i, col]
        if pd.isna(val):
            continue
        s = str(val).strip()
        if not s or s == "nan":
            continue
        num = re.sub(r'[0-9\.\,\s\-]+$', '', s).strip()
        if len(num) < 5:
            continue
        if re.search(r'[a-zA-ZÁáÉéÍíÓóÚúÑñ]', num):
            parts = num.split()
            if len(parts) >= 2:
                names.append(num)
    return names


def generar_usuario(nombre: str) -> tuple:
    nombre_clean = unidecode(str(nombre)).strip()
    partes = nombre_clean.split()
    while len(partes) < 3:
        partes.append("x")

    r1 = partes[0][:2].lower() + partes[1][0].lower() + partes[2][0].lower()
    r2 = partes[0][:2] + partes[1][0].lower() + partes[2][0].lower()

    vocales = []
    for letra in nombre_clean:
        if letra.lower() in "aeiou":
            vocales.append(letra)
            if len(vocales) == 8:
                break
    while len(vocales) < 8:
        vocales.append("0")

    mapeo = {"a": "4", "e": "3", "i": "1", "o": "0", "u": "9"}
    mapeados = [mapeo.get(v.lower(), v) for v in vocales]

    usuario = r1 + "-" + "".join(mapeados[:4])
    contrasena = r2 + "-" + "".join(mapeados[4:])

    return unidecode(usuario), unidecode(contrasena)


def build_table(data: list) -> html.Div:
    if not data:
        return html.Div()
    header = html.Tr([html.Th("#"), html.Th("Nombre completo")])
    rows = [header]
    for idx, name in enumerate(data, 1):
        rows.append(html.Tr([html.Td(str(idx)), html.Td(name)]))
    return html.Div([
        html.Div([
            html.Span("Vista previa de nombres detectados"),
            html.Span(f"({len(data)} registros)", className="count-badge"),
        ], style={
            "display": "flex", "alignItems": "center", "gap": "10px",
            "padding": "12px 16px", "fontWeight": "600", "color": "var(--blue)",
            "fontSize": "14px",
        }),
        html.Table([html.Thead(rows[0]), html.Tbody(rows[1:])]),
    ])


@callback(
    Output("status-msg", "children"),
    Output("table-container", "children"),
    Output("btn-generar", "disabled"),
    Output("btn-generar", "style"),
    Output("parsed-data", "data"),
    Input("upload-data", "contents"),
    State("upload-data", "filename"),
    prevent_initial_call=True,
)
def handle_upload(contents, filename):
    if contents is None:
        return no_update, no_update, no_update, no_update, no_update

    try:
        content_type, content_string = contents.split(",")
        decoded = base64.b64decode(content_string)
        buf = io.BytesIO(decoded)
        df_raw = pd.read_excel(buf, header=None, engine="openpyxl")
        nombres = extraer_nombres(df_raw)

        if not nombres:
            msg = html.Div(
                "No se pudieron detectar nombres en el archivo. "
                "Asegúrate de que tenga una columna con títulos como "
                "'Nombre completo', 'Nombre del participante', etc.",
                className="status-msg error",
            )
            return msg, html.Div(), True, {"display": "none"}, None

        msg = html.Div(
            f"Archivo '{filename}' cargado correctamente. "
            f"Se detectaron {len(nombres)} participantes.",
            className="status-msg success",
        )
        tbl = build_table(nombres)
        btn_style = {"display": "block"}
        return msg, tbl, False, btn_style, nombres

    except Exception as e:
        msg = html.Div(
            f"Error al leer el archivo: {str(e)}",
            className="status-msg error",
        )
        return msg, html.Div(), True, {"display": "none"}, None


@callback(
    Output("download-xlsx", "data"),
    Output("download-area", "children"),
    Input("btn-generar", "n_clicks"),
    State("parsed-data", "data"),
    prevent_initial_call=True,
)
def generar_archivo(n_clicks, nombres):
    if not nombres:
        return no_update, html.Div()

    rows = []
    for name in nombres:
        user, pwd = generar_usuario(name)
        rows.append({"Nombre completo": name, "Usuario": user, "Contraseña": pwd})

    df_out = pd.DataFrame(rows)
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df_out.to_excel(writer, index=False)
    buf.seek(0)

    result_msg = html.Div(
        f"Archivo generado con {len(nombres)} registros. La descarga ha comenzado.",
        className="status-msg success",
    )
    result_msg2 = html.Div([
        html.Span("", style={"fontSize": "20px"}),
        html.Span(
            f"Usuarios_y_Contrasenas.xlsx \u2014 {len(nombres)} registros",
            style={"color": "var(--blue)", "fontWeight": "600"},
        ),
    ], style={
        "textAlign": "center", "marginTop": "12px",
        "padding": "12px", "background": "rgba(61,90,150,0.06)",
        "borderRadius": "12px",
    })

    return dcc.send_bytes(buf.getvalue(), "Usuarios_y_Contrasenas.xlsx"), [result_msg, result_msg2]


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=8050)
