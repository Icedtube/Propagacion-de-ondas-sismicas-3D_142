Sistema de Simulación Sísmica de México
Descripción
Sistema interactivo desarrollado en Python y Streamlit para la simulación, análisis y visualización de eventos sísmicos en México.

La aplicación permite seleccionar un epicentro sobre un mapa, configurar parámetros sísmicos y analizar los efectos estimados mediante diferentes modelos geográficos, geológicos y visualizaciones tridimensionales.

Objetivo
Desarrollar una herramienta educativa e interactiva que facilite el estudio de los fenómenos sísmicos mediante simulaciones computacionales basadas en parámetros geográficos y geológicos.

Características
Selección de Epicentro
Selección del epicentro mediante un mapa interactivo.
Obtención automática de:
Estado.
Municipio.
Localidad.
Coordenadas geográficas.
Simulación Sísmica
Permite modificar:

Magnitud.
Profundidad.
Duración estimada.
El sistema calcula:

Energía liberada.
Clasificación del sismo.
Intensidad estimada.
Tiempo de llegada de ondas P.
Tiempo de llegada de ondas S.
Nivel de riesgo por estado.
Mapa de Ondas
Visualización geográfica del evento sísmico mediante:

Epicentro.
Ondas P.
Ondas S.
Alcance estimado de propagación.
Reporte de Daños
Generación automática de:

Estado con mayor intensidad estimada.
Nivel de riesgo.
Energía liberada.
Resumen de afectación potencial.
Análisis por Estado
Comparación de los estados de México considerando:

Distancia al epicentro.
Intensidad estimada.
Tiempo de arribo de la onda P.
Tiempo de arribo de la onda S.
Nivel de riesgo.
Modelo Geológico Tridimensional
Representación tridimensional de:

Superficie geológica.
Hipocentro.
Ondas sísmicas.
Profundidad del evento.
Simulación Tectónica
Visualización conceptual del origen de un sismo mediante:

Movimiento de placas tectónicas.
Falla geológica.
Formación del hipocentro.
Propagación de ondas sísmicas.
Historial Sísmico de México
Incluye información de eventos históricos relevantes:

Sismo de 1985.
Sismo de 2017.
Sismo de Chiapas 2017.
Sismo de Guerrero 2021.
Se muestran:

Fecha.
Magnitud.
Profundidad.
Ubicación.
Descripción del evento.
Recreación de Sismos Históricos
Permite cargar automáticamente los parámetros de un evento histórico para reproducirlo dentro del simulador.

Tecnologías Utilizadas
Lenguaje de Programación
Python
Librerías
Streamlit
Folium
Streamlit-Folium
Pandas
NumPy
Plotly
Instalación
Instalar las dependencias necesarias:

pip install streamlit folium streamlit-folium pandas numpy plotly
Ejecución
Ubicarse en la carpeta del proyecto:

cd "ondas sismicas MX"
Ejecutar la aplicación:

streamlit run app.py
Uso
Simulación Personalizada
Seleccionar un epicentro en el mapa.
Ajustar magnitud, profundidad y duración.
Presionar el botón "SIMULAR".
Analizar los resultados generados.
Consulta de Sismos Históricos
Abrir la pestaña "Historial Sísmico".
Seleccionar un evento histórico.
Consultar sus características.
Utilizar el botón "Recrear Sismo Histórico" para cargar sus parámetros en el simulador.
Estructura del Proyecto
ondas sismicas MX/
│
├── app.py
├── model.py
├── geo.py
├── visualizer.py
├── historico.py
├── README.md
└── LICENSE
Aplicaciones
Este proyecto puede utilizarse en:

Educación científica.
Geología.
Geofísica.
Simulación computacional.
Divulgación científica.
Análisis básico de fenómenos sísmicos.
Limitaciones
Los resultados generados por la aplicación son estimaciones académicas y educativas.

La aplicación no sustituye:

Sistemas oficiales de alerta sísmica.
Estudios geológicos profesionales.
Dictámenes de Protección Civil.
Información emitida por organismos oficiales.
Autores
Proyecto académico desarrollado para el estudio y simulación de fenómenos sísmicos mediante herramientas computacionales.
Angel Torres Velazquez
Grecia Valeria Lopez Lima
Emilio Corrales Martinez

Licencia
Licencia MIT.