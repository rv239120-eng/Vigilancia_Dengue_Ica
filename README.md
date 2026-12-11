# 🦟 Vigilancia epidemiológica del dengue en Ica
[![Abrir en Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://vigilancia-dengue-ica-bontqsatvynxkmw9sv6eth.streamlit.app/)

**👉 [Ver la app en vivo](https://vigilancia-dengue-ica-bontqsatvynxkmw9sv6eth.streamlit.app/)**
Dashboard interactivo en Python y Streamlit para analizar casos de dengue por semana y distrito en la provincia de Ica, Perú.

> ⚠️ **Los datos son simulados y tienen fines educativos.** No son estadísticas oficiales ni deben usarse para tomar decisiones de salud pública.

## Funcionalidades

- **Indicadores:** casos, incidencia por 100 mil habitantes, hospitalizados, letalidad y nivel de alerta.
- **Tendencia:** casos semanales, media móvil de 4 semanas y comparación entre años.
- **Canal endémico:** zonas de éxito, seguridad, alarma y epidemia según los cuartiles de años anteriores.
- **Mapa:** casos e incidencia en 14 distritos, con ranking y mapa de calor.
- **Perfil clínico:** pirámide por edad y sexo, forma clínica y serotipo.
- **Clima y vector:** temperatura, índice aédico y correlación con rezago de 0 a 10 semanas.
- **Datos:** tabla filtrada y descarga en CSV.

## Tecnologías

Python, Streamlit, Plotly, pandas y NumPy.

## Instalación y ejecución

```bash
pip install -U streamlit plotly pandas numpy
python -m streamlit run app_dengue.py --theme.base light --theme.primaryColor "#0F7C8C"
```

La app se abre en `http://localhost:8501`. El mapa base necesita conexión a internet.

## Uso con datos propios

Carga un CSV desde la barra lateral, con una fila por semana y distrito.

| Columnas | Tipo |
|---|---|
| `Fecha`, `Distrito`, `Poblacion`, `Casos` | Obligatorias |
| `Hospitalizados`, `Fallecidos` | Opcionales |
| `Sin signos`, `Con signos de alarma`, `Grave` | Opcionales (forma clínica) |
| `DENV-1`, `DENV-2`, `DENV-3` | Opcionales (serotipo) |
| `Temperatura`, `Humedad`, `Indice aedico` | Opcionales (clima y vector) |

Ejemplo:

```csv
Fecha,Distrito,Poblacion,Casos
2026-01-05,Ica,130000,12
2026-01-05,Parcona,58000,7
```

## Metodología

- **Incidencia:** casos / población × 100 000.
- **Letalidad:** fallecidos / casos × 100.
- **Canal endémico:** percentiles 25, 50 y 75 de los casos por semana epidemiológica. Requiere al menos dos años previos.
- **Alerta:** 🔴 si la última semana alcanza el umbral, 🟡 desde el 60 % del umbral y 🟢 por debajo.

## Limitaciones

- La población, los casos y las variables climáticas son simulados.
- La relación entre temperatura y casos está programada en la simulación, no es un hallazgo.
- El canal endémico incluye los años con brotes, lo que eleva sus límites.
- La distribución por edad y sexo es simulada, incluso al cargar un CSV.
- El mapa solo ubica los 14 distritos definidos en el código.

## Autor

**Ricardo Manuel Vargas Quispe**
Estudiante de Estadística, Universidad Nacional "San Luis Gonzaga" de Ica
[LinkedIn](https://linkedin.com/in/ricardomanuel-mq)
