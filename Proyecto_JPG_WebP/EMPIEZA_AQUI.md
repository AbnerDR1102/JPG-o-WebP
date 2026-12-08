# JPG o WebP para un catálogo web

Proyecto final de Análisis y exploración de datos · INC-2505

## Tu piloto ya está medido

Este proyecto abre con cuatro fotografías recibidas como WebP. El empaque de paleta corresponde a E01, el llavero metálico a L01, la cartera a T01 y el llavero de figura a T02. Las cuatro versiones JPG suman 107.575 kB y las cuatro versiones WebP, 52.956 kB. En este piloto el ahorro neto fue de 54.619 kB (50.8 %).

Primero abre la ficha de resultados o la pestaña **Comparar** del tablero. Observa la letra pequeña de la paleta. La siguiente evidencia es una lectura real de la etiqueta en las dos versiones. Después puedes sumar nuevas fotos de objetos distintos a la colección.

## Pregunta y diseño

**¿En qué tipos de fotografías conviene publicar WebP en lugar de JPG para reducir el peso de un catálogo y conservar el detalle que necesita el cliente?** El destinatario es la persona que prepara las fotos de los productos.

Cada fila representa una fotografía de una escena distinta. La fuente son las fotos que tú tomas y las mediciones que produce el programa. Cada foto da lugar a un JPG y a un WebP. Las dos versiones parten de la misma referencia con idénticas dimensiones. El peso y la similitud se calculan automáticamente. La lectura de texto se registra por separado.

Para el estudio completo se proponen 36 fotos, 12 de cada categoría. Es una meta de trabajo que puedes ajustar con tu docente. El piloto permite revisar foco, encuadre y lectura. Los archivos recibidos ya estaban codificados como WebP. Para el estudio final prefiere los archivos tal como los guarda la cámara y registra el formato de origen. Si reutilizas un objeto del piloto, vuelve a medirlo con el protocolo final y cuéntalo una sola vez.

| Código de archivo | Categoría | Ejemplo |
|---|---|---|
| E01 a E12 | Etiquetas | Caja de cereal, botella de champú o envoltura con letras pequeñas. |
| T01 a T12 | Texturas | Mezclilla, madera, tejido o esponja. |
| L01 a L12 | Fondos lisos | Taza, llave o cuchara contra un fondo uniforme. |

En el piloto todas las referencias usan hasta 800 píxeles de lado largo. En la fase final asigna los números al azar dentro de cada categoría antes de medir. El número 01 usa hasta 800 píxeles de lado largo, el 02 hasta 1200 y el 03 hasta 1600. El ciclo se repite. Con 12 fotos por categoría corresponden cuatro a cada tamaño objetivo. Se mantiene la proporción y se evita ampliar una fuente pequeña. La regresión utiliza los megapíxeles reales. Prefiere originales con un lado largo de al menos 1600 píxeles para poder estudiar los tres tamaños.

## Método de medición

- **Conversión.** Se corrige la orientación, se trabaja en RGB y se exportan ambas versiones con Pillow. Se usa calidad 80 en ambos codificadores, JPG con submuestreo 4:2:0 y WebP con compresión con pérdida, método 4. Cada codificador tiene su propia escala de calidad. La comparación corresponde a esos ajustes y a estas fotografías.
- **Peso.** Un kB equivale a 1000 bytes. El ahorro en kB se calcula como peso JPG menos peso WebP. El porcentaje se divide entre el peso JPG y se multiplica por 100. Un ahorro negativo indica que JPG quedó más ligero.
- **Detalle.** Para cada formato se calcula el índice de similitud estructural (SSIM) de la luminancia frente a la referencia ya redimensionada. Se usa una ventana de 7 × 7 y rango de intensidad 255. Un valor más próximo a 1 indica mayor similitud en esta medición.
- **Lectura humana.** En cada empaque elige una palabra pequeña que se lea en la referencia. Un compañero intenta leerla en cada versión al 100 %, antes de conocer la respuesta. Alterna el orden. Usa la hoja descargable del tablero para anotar «sí» o «no» en ambas columnas. Deja pendientes las observaciones que aún no se realizaron. Si la lectura falla con ambos formatos, revisa el encuadre o una resolución mayor.
- **Privacidad y resguardo.** Elige objetos propios. Revisa que la imagen no muestre rostros, domicilios, pantallas privadas o datos de compra. Conserva los originales en tu equipo. Las copias generadas llevan códigos y se exportan sin los metadatos de ubicación. Registra los aciertos de lectura sin nombres. Antes de compartir, revisa también el contenido visible de las fotos.

## Ejecutar en Windows

Descomprime el proyecto. La carpeta `fotos` ya contiene los cuatro archivos del piloto y `estudio.zip` contiene sus resultados. Puedes abrir el tablero directamente después de instalar las dependencias.

Con Python 3.12 instalado, abre PowerShell en la carpeta que contiene `app.py`. Ejecuta los comandos de uno en uno.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

El último comando abre el tablero en tu navegador. Para reproducir el piloto, ejecuta `.\.venv\Scripts\python.exe medir.py --piloto` en otra terminal de la misma carpeta. Genera `estudio.zip` con la tabla `mediciones.csv`, los parámetros en `metodo.json` y las dos versiones de cada foto. Puedes abrir ese archivo desde el Explorador de Windows.

Para la muestra final, agrega las fotos a `fotos` con los códigos de la tabla y conserva su extensión real. Puedes completar `objetos.csv` con sus nombres. Se aceptan JPG, PNG, WebP y AVIF si el códec está disponible. Ejecuta `.\.venv\Scripts\python.exe medir.py` sin la opción de piloto y actualiza el tablero. Esta corrida aplica las tres resoluciones y activa la inferencia y la segmentación cuando hay datos suficientes para calcularlas. Guarda una copia previa de `estudio.zip` si quieres conservar ambas corridas.

Para agregar soporte HEIC o HEIF a ese entorno usa `.\.venv\Scripts\python.exe -m pip install pillow-heif`. Para incorporar la revisión humana descarga la plantilla desde **Comparar → Comprobar si se leen las etiquetas**, completa las columnas de lectura y guarda `lectura.csv` junto a `app.py`. Conserva las columnas `id_foto` y `par`: vinculan cada lectura a las versiones exactas que se revisaron.

## Evidencias para la rúbrica

| Unidad | Evidencia que puedes explicar |
|---|---|
| U1 · Situación y datos | Pregunta de decisión, autoría de las fotos, categorías y variables numéricas, método y protocolo de privacidad. |
| U2 · Descriptiva | Media, mediana, desviación estándar muestral y rango por formato y categoría. Histograma, diagrama de caja del ahorro y fotos fuera de las cercas de Tukey por categoría. Inspecciona las fotos marcadas y explica qué observaste. |
| U3 · Limpieza | Tabla antes/después, imputación por mediana, capping y z-score. El control de incidencias introduce un faltante y un SSIM imposible en una copia identificada como ensayo. Conserva las mediciones observadas para la inferencia. |
| U4 · Inferencia | Prueba t pareada con hipótesis nula de diferencia media cero, valor p e intervalo del 95 %. Q–Q de las diferencias. Regresión lineal simple del peso WebP sobre megapíxeles, r de Pearson y gráfica de residuos. Revisa los supuestos y comenta la selección de objetos y los límites de generalización. |
| U5 · Exploración | K-means sobre ahorro porcentual y SSIM WebP. El tablero compara valores de k entre 2 y 6 cuando la muestra lo permite, selecciona por silueta y muestra perfiles con acciones sugeridas. Revisa si los grupos tienen sentido para tu catálogo. |
| U6 · Comunicación | Tablero de Streamlit con filtro y comparación visual. Para la exposición, muestra una foto, explica el patrón en toda la muestra y cierra con la decisión para un grupo concreto. Prueba el tablero con un compañero y anota qué cambiaste a partir de su uso. |

## Publicar la versión final

Al tener los datos y revisar las imágenes, sube a un repositorio de GitHub los archivos `app.py`, `analisis.py`, `requirements.txt` y `estudio.zip`. Incluye `lectura.csv` si ya completaste la revisión. Puedes añadir `medir.py` y esta guía para documentar el procedimiento. La carpeta `fotos` contiene los originales privados.

En Streamlit Community Cloud selecciona el repositorio, la rama y `app.py`, elige Python 3.12 si está disponible y publica. Abre el enlace desde una ventana privada para comprobar que tu docente pueda usar los filtros y ver las imágenes. [Guía oficial de publicación](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app)

Documentación del método

- [Formatos y parámetros de Pillow](https://pillow.readthedocs.io/en/stable/handbook/image-file-formats.html)
- [SSIM en scikit-image](https://scikit-image.org/docs/stable/api/skimage.metrics.html#skimage.metrics.structural_similarity)
- [Prueba t pareada en SciPy](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.ttest_rel.html)
- [Selección de k por silueta en scikit-learn](https://scikit-learn.org/stable/auto_examples/cluster/plot_kmeans_silhouette_analysis.html)
