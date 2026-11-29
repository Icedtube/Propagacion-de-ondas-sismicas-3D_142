from html import escape

import folium
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium


from model import (
    calcular_energia,
    clasificar_sismo,
    calcular_distancia,
    tiempo_onda_p,
    tiempo_onda_s,
    intensidad_estimada,
    riesgo,
    estado_mas_cercano,
    obtener_ubicacion
)
from geo import ESTADOS
from historico import SISMOS_HISTORICOS

from visualizer import (
    crear_escena_3d,
    crear_animacion_tectonica
)


# =====================================================
# CONFIGURACIÓN Y ESTADO DE LA APLICACIÓN
# =====================================================

st.set_page_config(
    page_title="Sistema de Simulación Sísmica de México",
    layout="wide"
)

VALORES_INICIALES = {
    "vista": "datos",
    "latitud": 19.4326,
    "longitud": -99.1332,
    "parametros": {"magnitud": 7.0, "profundidad": 30, "duracion": 30}
}

for clave, valor in VALORES_INICIALES.items():
    if clave not in st.session_state:
        st.session_state[clave] = valor


# =====================================================
# ESTILOS
# =====================================================

st.markdown("""
<style>
.block-container {
    padding-top: 3.5rem;
    max-width: 1400px;
}
.encabezado {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 18px;
    background: #611232;
    border-bottom: 5px solid #BC955C;
    border-radius: 6px;
    padding: 18px 24px;
    margin-bottom: 8px;
}
.encabezado .titulo {
    color: #FFFFFF;
    font-size: 1.7rem;
    font-weight: 700;
}
.encabezado .subtitulo {
    color: #F2E9DC;
    font-size: 0.95rem;
}
.encabezado-titulo {
    flex: 1 1 280px;
}
.analisis {
    flex: 2 1 520px;
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
    gap: 8px;
    background: #FFFFFF;
    border-top: 4px solid #BC955C;
    border-radius: 6px;
    padding: 10px;
}
.analisis .bloque {
    color: #1F1F1F;
    font-size: 0.78rem;
    line-height: 1.35;
}
.analisis .bloque strong {
    display: block;
    color: #611232;
    text-transform: uppercase;
    margin-bottom: 2px;
}
.seccion {
    border-left: 5px solid #BC955C;
    padding-left: 10px;
    font-size: 1.15rem;
    font-weight: 700;
    margin: 14px 0 10px 0;
}
.tarjeta {
    background: #FFFFFF;
    border: 1px solid #D9D9D9;
    border-top: 4px solid #611232;
    border-radius: 6px;
    padding: 10px 14px;
    margin-bottom: 10px;
    min-height: 88px;
}
.tarjeta .etiqueta {
    color: #666666;
    font-size: 0.75rem;
    text-transform: uppercase;
    letter-spacing: 0.04em;
}
.tarjeta .valor {
    color: #1F1F1F;
    font-size: 1.15rem;
    font-weight: 700;
    overflow-wrap: anywhere;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# FUNCIONES DE APOYO
# =====================================================

def seccion(titulo):
    st.markdown(
        f'<div class="seccion">{escape(titulo)}</div>',
        unsafe_allow_html=True
    )


def tarjetas(datos, columnas=3):
    cols = st.columns(columnas)
    for i, (etiqueta, valor) in enumerate(datos):
        with cols[i % columnas]:
            st.markdown(
                '<div class="tarjeta">'
                f'<div class="etiqueta">{escape(str(etiqueta))}</div>'
                f'<div class="valor">{escape(str(valor))}</div>'
                '</div>',
                unsafe_allow_html=True
            )


@st.cache_data(show_spinner=False, ttl=3600)
def consultar_ubicacion(latitud, longitud):
    return obtener_ubicacion(latitud, longitud)


def crear_mapa_base(centro, zoom):
    return folium.Map(location=centro, zoom_start=zoom)


def marcador_epicentro(latitud, longitud):
    return folium.CircleMarker(
        location=[latitud, longitud],
        radius=9,
        color="red",
        fill=True,
        fill_color="red",
        fill_opacity=0.9,
        popup="Epicentro"
    )


def crear_mapa_ondas(latitud, longitud, magnitud):
    mapa = crear_mapa_base([latitud, longitud], 6)
    marcador_epicentro(latitud, longitud).add_to(mapa)

    # (color, radio base en metros, nombre)
    ondas = [
        ("blue", magnitud * 10000, "Onda P"),
        ("red", magnitud * 7000, "Onda S")
    ]

    for color, radio, nombre in ondas:
        for multiplicador in [1, 2, 3]:
            folium.Circle(
                location=[latitud, longitud],
                radius=radio * multiplicador,
                color=color,
                weight=2,
                fill=False,
                opacity=0.6,
                tooltip=nombre
            ).add_to(mapa)

    return mapa


def analizar_estados(latitud, longitud, magnitud):
    filas = []

    for estado, datos in ESTADOS.items():
        distancia = calcular_distancia(
            latitud, longitud, datos["lat"], datos["lon"]
        )
        intensidad = intensidad_estimada(
            magnitud, distancia, datos["factor_suelo"]
        )
        filas.append({
            "Estado": estado,
            "Distancia (km)": round(distancia, 1),
            "Onda P (s)": round(tiempo_onda_p(distancia), 1),
            "Onda S (s)": round(tiempo_onda_s(distancia), 1),
            "Intensidad": round(intensidad, 2),
            "Riesgo": riesgo(intensidad)
        })

    return (
        pd.DataFrame(filas)
        .sort_values(
            ["Intensidad", "Distancia (km)"],
            ascending=[False, True]
        )
        .reset_index(drop=True)
    )


def mostrar_encabezado(espacio, magnitud, profundidad, duracion,
                       latitud, longitud, ubicacion):
    df = analizar_estados(latitud, longitud, magnitud)
    categoria = clasificar_sismo(magnitud)
    lugar = f'{ubicacion["municipio"]}, {ubicacion["estado"]}'

    planteamiento = (
        f"Se simula un sismo de magnitud {magnitud:.1f} "
        f"(categoría: {categoria}), a {profundidad} km de profundidad "
        f"y con duración de {duracion} s. Epicentro: {lugar}."
    )

    if df.empty:
        prioridad = "las zonas cercanas al epicentro"
        resultado = "No hay datos por estado para comparar."
    else:
        principal = df.iloc[0]
        prioridad = ", ".join(df["Estado"].head(3))
        resultado = (
            f'La mayor intensidad estimada corresponde a '
            f'{principal["Estado"]} ({principal["Intensidad"]:.2f}), '
            f'con riesgo: {principal["Riesgo"]}.'
        )
        planteamiento += (
            " Se requiere identificar las zonas con mayor posible "
            "afectación."
        )

    solucion_1 = (
        f"Respuesta: dar prioridad de revisión a {prioridad}; verificar "
        "daños en viviendas, escuelas y hospitales, y preparar rutas "
        "de evacuación y puntos de reunión."
    )
    solucion_2 = (
        f"Prevención: en {prioridad}, evaluar la resistencia de las "
        "construcciones y el tipo de suelo, realizar simulacros y "
        "actualizar los planes de protección civil."
    )
    conclusion = (
        f"{resultado} Es una estimación del simulador y no sustituye "
        "una evaluación oficial."
    )

    bloques = [
        ("Planteamiento del problema", planteamiento),
        ("Primera solución", solucion_1),
        ("Segunda solución", solucion_2),
        ("Conclusiones", conclusion)
    ]

    cuadro = "".join(
        f'<div class="bloque"><strong>{titulo}</strong>'
        f'{escape(texto)}</div>'
        for titulo, texto in bloques
    )

    espacio.markdown(
        '<div class="encabezado">'
        '<div class="encabezado-titulo">'
        '<div class="titulo">Sistema de Simulación Sísmica de México</div>'
        '<div class="subtitulo">Análisis y simulación de propagación '
        'sísmica basada en parámetros geográficos y geológicos</div>'
        '</div>'
        f'<div class="analisis">{cuadro}</div>'
        '</div>',
        unsafe_allow_html=True
    )


def iniciar_simulacion(magnitud, profundidad, duracion):
    st.session_state.parametros = {
        "magnitud": magnitud,
        "profundidad": profundidad,
        "duracion": duracion
    }
    st.session_state.vista = "resultados"


def volver_a_datos():
    st.session_state.vista = "datos"


# =====================================================
# ENCABEZADO
# =====================================================

# Se reserva el espacio y se llena cuando ya se conocen los datos
espacio_encabezado = st.empty()

st.caption(
    "Herramienta de simulación. Los resultados son estimaciones y no "
    "constituyen información oficial ni una alerta sísmica."
)

latitud = st.session_state.latitud
longitud = st.session_state.longitud
ubicacion = consultar_ubicacion(latitud, longitud)


# =====================================================
# VISTA 1: CAPTURA DE DATOS
# =====================================================

if st.session_state.vista == "datos":

    parametros = st.session_state.parametros
    panel, area_mapa = st.columns([1, 2], gap="large")

    with panel:
        seccion("Datos del evento")

        with st.container(border=True):
            magnitud = st.slider(
                "Magnitud",
                min_value=1.0,
                max_value=9.5,
                value=parametros["magnitud"],
                step=0.1
            )
            profundidad = st.number_input(
                "Profundidad (km)",
                min_value=1,
                max_value=700,
                value=parametros["profundidad"]
            )
            duracion = st.number_input(
                "Duración estimada (s)",
                min_value=1,
                max_value=300,
                value=parametros["duracion"]
            )

        st.button(
            "▶ SIMULAR",
            type="primary",
            use_container_width=True,
            on_click=iniciar_simulacion,
            args=(magnitud, profundidad, duracion)
        )

    with area_mapa:
        seccion("Seleccione el epicentro")
        st.caption("Haga clic en cualquier punto del mapa.")

        mapa = crear_mapa_base([23.6345, -102.5528], 5)

        capa_epicentro = folium.FeatureGroup(name="Epicentro")
        marcador_epicentro(latitud, longitud).add_to(capa_epicentro)

        datos_mapa = st_folium(
            mapa,
            feature_group_to_add=capa_epicentro,
            returned_objects=["last_clicked"],
            use_container_width=True,
            height=480,
            key="mapa_seleccion"
        )

        clic = (datos_mapa or {}).get("last_clicked")

        # Se compara con el último clic ya procesado para no repetirlo
        if clic and clic != st.session_state.get("ultimo_clic"):
            st.session_state.ultimo_clic = clic
            st.session_state.latitud = clic["lat"]
            st.session_state.longitud = clic["lng"]
            st.rerun()

    mostrar_encabezado(
        espacio_encabezado, magnitud, profundidad, duracion,
        latitud, longitud, ubicacion
    )

    estado_actual = estado_mas_cercano(latitud, longitud, ESTADOS)

    seccion("Epicentro seleccionado")
    tarjetas([
        ("Estado", ubicacion["estado"]),
        ("Municipio", ubicacion["municipio"]),
        ("Localidad", ubicacion["localidad"]),
        ("Latitud", f"{latitud:.4f}"),
        ("Longitud", f"{longitud:.4f}"),
        ("Altitud de referencia",
         f'{ESTADOS[estado_actual]["altitud"]} m')
    ])


# =====================================================
# VISTA 2: RESULTADOS
# =====================================================

else:

    magnitud = st.session_state.parametros["magnitud"]
    profundidad = st.session_state.parametros["profundidad"]
    duracion = st.session_state.parametros["duracion"]

    energia = calcular_energia(magnitud)
    categoria = clasificar_sismo(magnitud)
    df = analizar_estados(latitud, longitud, magnitud)

    mostrar_encabezado(
        espacio_encabezado, magnitud, profundidad, duracion,
        latitud, longitud, ubicacion
    )

    st.button("← Nueva simulación", on_click=volver_a_datos)

# ==========================================
    # CREACIÓN DE LAS PESTAÑAS (TABS)
    # ==========================================
    tab_mapa, tab_reporte, tab_estados, tab_3d, tab_tectonica, tab_historico = st.tabs([
        " Mapa de Ondas",
        " Reporte de Daños",
        " Análisis por Estado",
        " Vista 3D",
        " Simulación Tectónica",
        " Historial Sísmico"
    ])

    # ---------- MAPA DE ONDAS ----------
    with tab_mapa:
        tarjetas([
            ("Magnitud", f"{magnitud:.1f}"),
            ("Profundidad", f"{profundidad} km"),
            ("Categoría", categoria)
        ])

        st_folium(
            crear_mapa_ondas(latitud, longitud, magnitud),
            returned_objects=[],
            use_container_width=True,
            height=550,
            key="mapa_ondas"
        )

        st.markdown(
            "🔵 **Ondas P:** más rápidas, llegan primero. &nbsp;&nbsp; "
            "🔴 **Ondas S:** más lentas, llegan después."
        )
        st.caption("Los círculos son una representación ilustrativa.")

    # ---------- REPORTE DE DAÑOS ----------
    with tab_reporte:
        seccion("Reporte preliminar de afectación estimada")

        if df.empty:
            st.warning("No hay estados disponibles para analizar.")
        else:
            principal = df.iloc[0]

            tarjetas([
                ("Ubicación del epicentro",
                 f'{ubicacion["localidad"]}, {ubicacion["municipio"]}, '
                 f'{ubicacion["estado"]}'),
                ("Coordenadas", f"{latitud:.4f}, {longitud:.4f}"),
                ("Categoría del sismo", categoria),
                ("Magnitud", f"{magnitud:.1f}"),
                ("Profundidad", f"{profundidad} km"),
                ("Duración estimada", f"{duracion} s"),
                ("Energía liberada", f"{energia:.2e} J"),
                ("Estado con mayor intensidad", principal["Estado"]),
                ("Intensidad y riesgo máximos",
                 f'{principal["Intensidad"]:.2f} - {principal["Riesgo"]}')
            ])

            st.info(
                f'Según el modelo, **{principal["Estado"]}** presenta la '
                f'mayor intensidad estimada. Su punto de referencia está a '
                f'{principal["Distancia (km)"]:.1f} km del epicentro; la '
                f'onda P llegaría en {principal["Onda P (s)"]:.1f} s y la '
                f'onda S en {principal["Onda S (s)"]:.1f} s.'
            )

            seccion("Estados por nivel de riesgo")
            resumen = (
                df.groupby("Riesgo", sort=False)
                .agg(
                    Cantidad=("Estado", "count"),
                    Estados=("Estado", ", ".join)
                )
                .reset_index()
            )
            st.table(resumen)

            seccion("Zonas de atención prioritaria (mayor intensidad)")
            st.dataframe(
                df.head(5),
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                "El reporte estima intensidad y riesgo por estado. No "
                "calcula víctimas, pérdidas económicas ni daños a edificios."
            )
      # ---------- ANÁLISIS POR ESTADO ----------
    with tab_estados:

        seccion("Análisis de propagación")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

    # ---------- VISTA 3D ----------
    with tab_3d:

        seccion("Visualización tridimensional")

        st.plotly_chart(
            crear_escena_3d(profundidad),
            use_container_width=True
        )

    # ---------- SIMULACIÓN TECTÓNICA ----------
    with tab_tectonica:

        seccion("Simulación tectónica")

        st.plotly_chart(
            crear_animacion_tectonica(),
            use_container_width=True
        )

    # ---------- HISTORIAL SÍSMICO ----------
    with tab_historico:

        seccion("Historial Sísmico de México")

        nombres = [
            s["nombre"]
            for s in SISMOS_HISTORICOS
            
        ]

        seleccionado = st.selectbox(
            "Seleccione un sismo histórico",
            nombres
        )

        sismo = next(
            x
            for x in SISMOS_HISTORICOS
            if x["nombre"] == seleccionado
        )

        tarjetas([
            ("Nombre", sismo["nombre"]),
            ("Fecha", sismo["fecha"]),
            ("Magnitud", sismo["magnitud"]),
            ("Profundidad", f'{sismo["profundidad"]} km'),
            ("Latitud", sismo["latitud"]),
            ("Longitud", sismo["longitud"])
        ])

        st.info(sismo["descripcion"])

        # Botón para recrear el sismo
        if st.button("Recrear Sismo Histórico", type="primary"):
            st.session_state.parametros = {
                "magnitud": sismo["magnitud"],
                "profundidad": sismo["profundidad"],
                "duracion": 60
            }
            st.session_state.latitud = sismo["latitud"]
            st.session_state.longitud = sismo["longitud"]
            st.session_state.vista = "resultados"
            
            # Mostrar mensaje ANTES del rerun
            st.success(f'✅ Sismo "{sismo["nombre"]}" cargado. Recargando simulador...')
            
            
            # Pausa breve para que el usuario vea el mensaje (opcional)
            import time
            time.sleep(1.5)
            
            st.rerun()

        mapa_historico = folium.Map(
            location=[sismo["latitud"], sismo["longitud"]],
            zoom_start=6
        )

        folium.Marker(
            location=[sismo["latitud"], sismo["longitud"]],
            popup=sismo["nombre"],
            icon=folium.Icon(color="red")
        ).add_to(mapa_historico)

        st_folium(
            mapa_historico,
            use_container_width=True,
            height=500,
            key=f'mapa_historico_{sismo["nombre"]}'
        )