# Tablero en Streamlit – Tiendas Walmart y ventas por estado

Prototipo (MVP) del producto del proyecto integrador. Reproduce los resultados del informe y agrega el Spearman parcial (controlando población) junto al bruto.

## Probarlo en tu computadora
Abre una terminal **dentro de esta carpeta** (en VS Code: *Terminal → New Terminal* con la carpeta `07_app_streamlit` abierta) y ejecuta:
```
pip install -r requirements.txt
streamlit run app.py
```
Se abre en http://localhost:8501. Con todos los filtros por defecto debe mostrar 48 estados con ventas, 4,654 tiendas, 8,399 registros, USD 14.92 M, ρ = 0.73 (bruto) y −0.09 (parcial).

> Es importante ejecutar el comando desde esta carpeta: ahí están `.streamlit/config.toml` (tema oscuro y servicio de archivos estáticos) y `static/` (contornos del mapa).

## Qué trae
- **Mapa por estado** (proyección Albers USA, con Alaska y Hawái como recuadros): se colorea por métrica (ventas, ganancia, ventas por tienda, registros, tiendas) o por nivel de presencia. **Haz clic en un estado** para abrir su detalle.
- **Filtros** (región, nivel de presencia, año, categoría, segmento) en una sola fila, con botón *Restablecer* y resumen de filtros activos.
- **Indicadores** (estados, tiendas, registros, ventas, ganancia, ventas por tienda) y una tarjeta con ρ bruto frente a ρ parcial.
- **Ranking** de los 10 mayores según la métrica elegida.
- **Detalle del estado**: tipos de tienda, participación por categoría y segmento, y ventas por año.
- **Pestañas**: Asociación (dispersiones con línea de tendencia y Spearman), Categoría y segmento, Evolución anual, Tabla (con descarga CSV) y Notas metodológicas.

## Publicarlo gratis (Streamlit Community Cloud)
1. Crea una cuenta en GitHub y un repositorio público (por ejemplo `walmart-ventas-estado`).
2. Sube el **contenido** de esta carpeta (`app.py`, `requirements.txt`, `data/`, `static/`, `.streamlit/`) a la **raíz** del repositorio. Si lo dejas dentro de una subcarpeta, el tema y el mapa sin conexión no se activan.
3. Entra a https://share.streamlit.io con tu cuenta de GitHub, elige *Create app*, selecciona el repositorio, la rama `main` y el archivo `app.py`.
4. Pulsa *Deploy*. En un par de minutos tendrás un enlace público para enviarle al profesor.

## Si cambias los datos
Edita la base en `../04_datos/` y ejecuta `python prepare_data.py` para regenerar `data/estados.csv` y `data/cubo.csv`.

## Estructura
- `app.py`: la aplicación.
- `prepare_data.py`: genera los dos CSV de `data/` a partir del Excel del proyecto.
- `data/estados.csv`, `data/cubo.csv`: datos que lee la app (el Excel completo no hace falta en la nube).
- `data/us_states.geojson`: contornos de los estados (GeoJSON público simplificado de los proyectos folium y PublicaMundi, con el Distrito de Columbia). Puerto Rico no se dibuja; sí aparece en el ranking y la tabla.
- `static/usa_110m.json`: base geográfica de Plotly (licencia MIT) servida en local para que el mapa funcione sin internet. Si `enableStaticServing` está desactivado, Plotly la descarga de su CDN.
- `.streamlit/config.toml`: tema oscuro (paleta tomada de la imagen de referencia) y opciones del servidor.

## Limitaciones que el propio tablero declara
Fechas de venta simuladas (+10 años sobre 2012-2015) · origen del archivo de ventas no acreditado · tiendas del listado de noviembre de 2018 · solo 48 estados con ventas · asociación, no causalidad.
