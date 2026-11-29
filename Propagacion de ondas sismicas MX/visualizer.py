import numpy as np
import plotly.graph_objects as go


def crear_escena_3d(profundidad):

    fig = go.Figure()

    # ==========================
    # TERRENO CON RELIEVE
    # ==========================

    x = np.linspace(0, 100, 50)
    y = np.linspace(0, 100, 50)

    X, Y = np.meshgrid(x, y)

    Z = (
        4 * np.sin(X / 10)
        + 3 * np.cos(Y / 12)
        + 2 * np.sin((X + Y) / 15)
    )

    fig.add_trace(

        go.Surface(

            x=X,
            y=Y,
            z=Z,

            colorscale="Earth",

            name="Superficie",

            showscale=False,

            opacity=1.0
        )
    )

    # ==========================
    # HIPOCENTRO
    # ==========================

    fig.add_trace(

        go.Scatter3d(

            x=[50],
            y=[50],
            z=[-profundidad],

            mode="markers+text",

            marker=dict(
                size=18,
                color="red"
            ),

            text=["HIPOCENTRO"],

            textposition="top center",

            name="Hipocentro"
        )
    )

    # ==========================
    # ONDA P
    # ==========================

    theta = np.linspace(0, 2*np.pi, 100)

    radio_p = 12

    x_p = 50 + radio_p * np.cos(theta)
    y_p = 50 + radio_p * np.sin(theta)
    z_p = np.full_like(theta, -profundidad)

    fig.add_trace(

        go.Scatter3d(

            x=x_p,
            y=y_p,
            z=z_p,

            mode="lines",

            line=dict(
                color="blue",
                width=8
            ),

            name="Onda P"
        )
    )

    # ==========================
    # ONDA S
    # ==========================

    radio_s = 20

    x_s = 50 + radio_s * np.cos(theta)
    y_s = 50 + radio_s * np.sin(theta)
    z_s = np.full_like(theta, -profundidad)

    fig.add_trace(

        go.Scatter3d(

            x=x_s,
            y=y_s,
            z=z_s,

            mode="lines",

            line=dict(
                color="red",
                width=8
            ),

            name="Onda S"
        )
    )

    fig.update_layout(

        title="Modelo Geológico Tridimensional",

        height=850,

        scene=dict(

            xaxis_title="Este-Oeste",

            yaxis_title="Norte-Sur",

            zaxis_title="Profundidad (km)",

            zaxis=dict(
                autorange="reversed"
            ),

            camera=dict(
                eye=dict(
                    x=1.7,
                    y=1.5,
                    z=1.2
                )
            )
        )
    )

    return fig

def crear_animacion_tectonica():

    fig = go.Figure()

    frames = []

    for paso in range(15):

        compresion = paso * 0.6

        izquierda_x = [
            5 + compresion,
            45 + compresion,
            45 + compresion,
            5 + compresion
        ]

        derecha_x = [
            55 - compresion,
            95 - compresion,
            95 - compresion,
            55 - compresion
        ]

        data = []

        # PLACA DE COCOS

        data.append(

            go.Mesh3d(

                x=izquierda_x,
                y=[0, 0, 50, 50],
                z=[-5, -5, -20, -20],

                color="orange",

                opacity=0.90,

                name="Placa de Cocos"
            )
        )

        # PLACA NORTEAMERICANA

        data.append(

            go.Mesh3d(

                x=derecha_x,
                y=[0, 0, 50, 50],
                z=[-5, -5, -20, -20],

                color="brown",

                opacity=0.90,

                name="Placa Norteamericana"
            )
        )

        # FALLA

        data.append(

            go.Scatter3d(

                x=[50, 50],
                y=[0, 50],
                z=[0, -25],

                mode="lines",

                line=dict(
                    color="black",
                    width=12
                ),

                name="Falla"
            )
        )

        # HIPOCENTRO APARECE DESPUÉS

        if paso >= 8:

            data.append(

                go.Scatter3d(

                    x=[50],
                    y=[25],
                    z=[-15],

                    mode="markers+text",

                    marker=dict(
                        size=14,
                        color="red"
                    ),

                    text=["HIPOCENTRO"],

                    textposition="top center"
                )
            )

        # ONDAS

        if paso >= 10:

            theta = np.linspace(
                0,
                2 * np.pi,
                120
            )

            radio_p = (paso - 9) * 3
            radio_s = (paso - 9) * 2

            data.append(

                go.Scatter3d(

                    x=50 + radio_p * np.cos(theta),

                    y=25 + radio_p * np.sin(theta),

                    z=np.full_like(
                        theta,
                        -15
                    ),

                    mode="lines",

                    line=dict(
                        color="blue",
                        width=8
                    ),

                    name="Onda P"
                )
            )

            data.append(

                go.Scatter3d(

                    x=50 + radio_s * np.cos(theta),

                    y=25 + radio_s * np.sin(theta),

                    z=np.full_like(
                        theta,
                        -15
                    ),

                    mode="lines",

                    line=dict(
                        color="red",
                        width=8
                    ),

                    name="Onda S"
                )
            )

        frames.append(

            go.Frame(

                data=data,

                name=str(paso)
            )
        )

    fig.frames = frames

    fig.add_traces(frames[0].data)

    fig.update_layout(

        title="Simulación Tectónica de Generación de un Sismo",

        height=850,

        scene=dict(

            xaxis_title="Movimiento de placas",

            yaxis_title="Falla geológica",

            zaxis_title="Profundidad",

            camera=dict(
                eye=dict(
                    x=1.8,
                    y=1.3,
                    z=0.8
                )
            )
        ),

        updatemenus=[

            dict(

                type="buttons",

                buttons=[

                    dict(

                        label="▶ Reproducir",

                        method="animate",

                        args=[
                            None,
                            {
                                "frame": {
                                    "duration": 500,
                                    "redraw": True
                                }
                            }
                        ]
                    ),

                    dict(

                        label="⏸ Pausar",

                        method="animate",

                        args=[
                            [None],
                            {
                                "mode": "immediate"
                            }
                        ]
                    )

                ]
            )
        ]
    )

    return fig