# La evolución del sonido: dashboard interactivo

Dashboard hecho con **Streamlit** y **Plotly Express** a partir del análisis exploratorio del Certamen 2 (Taller de Visualización de la Información, Universidad del Desarrollo).

**Pregunta que responde:** ¿cómo cambió el sonido de la música en Spotify entre 1921 y 2020, y qué perfiles de canciones se forman según sus características sonoras?

**App en vivo:** https://evolucion-del-sonido-dahya988nztcqvljpc8b7c.streamlit.app/

<img width="1919" height="887" alt="image" src="https://github.com/user-attachments/assets/49abfeb8-931c-47f4-95e5-15a03d06783f" />


## Integrantes

- Catalina Ortega
- Joaquín Reyes

## Datos

- Fuente: Kaggle, *Spotify Dataset 1921-2020, 600k+ Tracks* (`tracks.csv`, 586.672 filas originales).
- Se aplicó la limpieza del Certamen 2 (nulos, `tempo = 0`, `time_signature = 0`, fechas fuera de rango, duplicados y canciones de más de 20 minutos).
- **Trabajamos con una muestra aleatoria de 40.000 canciones** (`random_state=42`), porque el archivo original pesa más de 25 MB. Está en `data/canciones_limpias.csv`.

## Qué tiene el dashboard

- **Filtros globales** en el panel lateral: año de lanzamiento, perfil de canción y contenido explícito.
- **4 KPIs** que se comparan contra el total sin filtros.
- **Evolución en el tiempo:** histograma de una variable y línea del promedio por año, cada uno con su selector.
- **Perfiles de canciones:** segmentación con K-Means (k = 5), dispersión, radar, tabla de perfiles y un selector para ver un perfil en detalle.
- **Explorar más a fondo:** coordenadas paralelas coloreadas por año y un sunburst de década y perfil.
- **Hallazgos** escritos, coherentes con el Certamen 2.

## Qué cambió desde la beta 2.1.0

A partir de la retroalimentación del Hito 1:

- Sacamos los emojis de la app.
- Cambiamos el diseño a un tema oscuro con verde, inspirado en Spotify.
- Reescribimos los comentarios del código con un lenguaje más simple.
- Agregamos los gráficos que faltaban (coordenadas paralelas y sunburst), el detalle por perfil y el bloque de hallazgos.

## Estructura del repositorio

```
├── app.py                     # La app de Streamlit
├── requirements.txt           # Librerías que instala Streamlit Cloud
├── data/
│   └── canciones_limpias.csv  # Muestra limpia del Certamen 2
├── .streamlit/
│   └── config.toml            # Tema oscuro
├── .gitignore
└── README.md
```

## Correrla en el computador

```bash
pip install -r requirements.txt
streamlit run app.py
```
