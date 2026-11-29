import math

from geopy.geocoders import Nominatim


def calcular_energia(magnitud):
    return 10 ** (1.5 * magnitud + 4.8)


def clasificar_sismo(magnitud):

    if magnitud < 4:
        return "Ligero"

    elif magnitud < 5:
        return "Moderado"

    elif magnitud < 6:
        return "Fuerte"

    elif magnitud < 7:
        return "Mayor"

    else:
        return "Gran Terremoto"


def calcular_distancia(lat1, lon1, lat2, lon2):

    R = 6371

    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)

    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(dlon / 2) ** 2
    )

    c = 2 * math.atan2(
        math.sqrt(a),
        math.sqrt(1 - a)
    )

    return R * c


def tiempo_onda_p(distancia):
    return distancia / 6


def tiempo_onda_s(distancia):
    return distancia / 3.5


def intensidad_estimada(
    magnitud,
    distancia,
    factor_suelo
):

    intensidad = (
        magnitud * factor_suelo * 100
    ) / (distancia + 50)

    return intensidad


def riesgo(intensidad):

    if intensidad >= 8:
        return "Muy Alto"

    elif intensidad >= 5:
        return "Alto"

    elif intensidad >= 3:
        return "Moderado"

    else:
        return "Bajo"


def estado_mas_cercano(
    latitud,
    longitud,
    estados
):

    estado_cercano = None

    distancia_minima = float("inf")

    for estado, datos in estados.items():

        distancia = calcular_distancia(
            latitud,
            longitud,
            datos["lat"],
            datos["lon"]
        )

        if distancia < distancia_minima:

            distancia_minima = distancia

            estado_cercano = estado

    return estado_cercano


def obtener_ubicacion(
    latitud,
    longitud
):

    try:

        geolocator = Nominatim(
            user_agent="simulador_sismico"
        )

        location = geolocator.reverse(
            f"{latitud}, {longitud}",
            language="es"
        )

        if location:

            direccion = location.raw.get(
                "address",
                {}
            )

            estado = direccion.get(
                "state",
                "No disponible"
            )

            municipio = (
                direccion.get("county")
                or direccion.get("city")
                or direccion.get("municipality")
                or "No disponible"
            )

            localidad = (
                direccion.get("town")
                or direccion.get("village")
                or direccion.get("suburb")
                or direccion.get("city")
                or "No disponible"
            )

            return {
                "estado": estado,
                "municipio": municipio,
                "localidad": localidad
            }

    except:

        pass

    return {
        "estado": "No disponible",
        "municipio": "No disponible",
        "localidad": "No disponible"
    }