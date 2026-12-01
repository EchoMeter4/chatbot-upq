# Chatbot de información oficial de la UPQ

Tarea Especial 2 de Fundamentos de Inteligencia Artificial (grupo TIID215), Universidad Politécnica de Querétaro.

## Integrantes

- Angel Gael Tovar Serratos

## Funcionamiento

1. El usuario escribe una pregunta en el chat.
2. El texto se limpia (minúsculas, sin acentos ni signos) con la misma función usada en el entrenamiento.
3. El vectorizador TF-IDF convierte la pregunta en un vector numérico.
4. El modelo SVM predice la intención y la probabilidad de esa predicción.
5. Si la probabilidad es mayor o igual al umbral (0.45), se muestra la respuesta oficial de esa intención. Si es menor, o si el modelo la clasifica en la clase `fuera_de_tema` (entrenada con preguntas que no son de la universidad), se muestra un mensaje de fallback con los temas disponibles y el contacto general de la universidad.

## Resultados

Se entrenaron y compararon dos algoritmos con el mismo conjunto de datos y la misma partición (80% entrenamiento, 20% prueba, estratificada) y además con validación cruzada de 5 particiones:

| Modelo | Accuracy (prueba) | F1-macro (prueba) | F1-macro (validación cruzada) |
|---|---|---|---|
| SVM lineal (seleccionado) | 0.861 | 0.862 | 0.848 ± 0.020 |
| Naive Bayes Multinomial | 0.808 | 0.813 | 0.806 ± 0.016 |

Se seleccionó el SVM lineal ya que tiene mejor F1-macro y sus probabilidades separan mejor las preguntas válidas de las preguntas fuera de tema. Los hiperparámetros (tamaño de n-gramas, `C`, pesos de clase y `alpha`) se eligieron con `GridSearchCV` usando solo el conjunto de entrenamiento. Con el umbral de 0.45 el bot responde el 79% de las preguntas válidas de prueba, acertando el 96% de las que responde, y rechaza 15 de 16 preguntas fuera de tema que no se usaron en el entrenamiento. Las matrices de confusión, el análisis de errores y la justificación del umbral están en `entrenamiento.ipynb`.

## Instalación

Se necesita Python 3.11 o superior.

**1. Clonar el repositorio**

```bash
git clone <URL_DEL_REPOSITORIO>
cd chatbot-upq
```

**2. Crear y activar el entorno virtual**

macOS / Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

**3. Instalar dependencias**

```bash
pip install -r requirements.txt
```

## Paso 1: Entrenar el modelo

Los archivos `.pkl` ya vienen en la carpeta `modelos/`, por lo cual este paso es opcional si solo se quiere probar la app. Para volver a entrenar:

Opción A, abrir el notebook y ejecutar todas las celdas en orden:

```bash
jupyter notebook entrenamiento.ipynb
```

Opción B, ejecutarlo completo desde la terminal:

```bash
jupyter nbconvert --to notebook --execute --inplace entrenamiento.ipynb
```

Al terminar se generan de nuevo `modelos/modelo.pkl`, `modelos/vectorizador.pkl` y `modelos/respuestas.json`.

## Paso 2: Levantar la interfaz

```bash
streamlit run app.py
```

En Mac también se puede dar doble clic a `ejecutar.command`, el cual crea el entorno virtual, instala lo necesario y levanta la app.

Se abre en el navegador en `http://localhost:8501`. En la barra lateral se puede activar o desactivar la vista de la intención detectada y su nivel de confianza.

Preguntas de ejemplo:

- ¿Qué carreras tiene la UPQ?
- ¿Cuánto cuesta la reinscripción?
- ¿Cómo me titulo?
- ¿Hay transporte escolar?
- Extensión de la biblioteca
- ¿A qué hora pasa el pollo?
- Olvidé mi contraseña del SII
- ¿Cuándo es el primer parcial?
- ¿Cuál es la receta del pozole? (fuera de tema, debe responder con el fallback)

## Modismos de la comunidad UPQ

Además de las preguntas formales, el corpus incluye la forma en que los alumnos preguntan en realidad, ya que esas palabras no aparecen en ningún documento oficial y sin ellas el modelo no las reconocería:

| Modismo | Significado | Intención |
|---|---|---|
| el pollo | Transporte institucional ("pollo frito" o "tacos de pollo" se entrenaron como `fuera_de_tema` para no confundirlos) | transporte |
| la poli | La UPQ | varias |
| cardenal, cardenales | Alumnos de la UPQ | saludo, despedida |
| el cuatri, la reinscri | Cuatrimestre, reinscripción | reinscripcion |
| el recurse, me tronaron / me tumbaron una materia | Recursamiento, reprobar | recursamiento_etc |
| el CAAL, LE | Centro de autoaprendizaje y pestaña de Lengua Extranjera del SII | idiomas |
| ocupo (mi kárdex, factura...) | Necesito | varias |

## Intenciones del corpus

| Intención | Tema |
|---|---|
| saludo | Saludo y presentación del asistente |
| despedida | Agradecimiento y despedida |
| oferta_educativa | Carreras y modelo cuatrimestral |
| admision | Proceso de admisión de nuevo ingreso y equivalencia |
| ubicacion_contacto | Dirección, teléfono, correo y redes oficiales |
| reinscripcion | Requisitos, costos y fechas de reinscripción |
| recursamiento_etc | Recursamiento de materias y ETC |
| becas | Becas institucionales y exención de pago |
| transporte | Transporte institucional y rutas |
| titulacion | Requisitos, costos y contacto de titulación |
| kardex_constancias | Constancias, comprobantes y kárdex en el SII |
| facturacion | Requisitos y proceso de facturación |
| estadias_servicio_social | Estancias, estadías, servicio social, dual y movilidad |
| idiomas | Inglés y Centro de Idiomas |
| directorio_extensiones | Extensiones telefónicas de las áreas |
| beca_embajadores | Beca Embajadores de movilidad internacional (requisitos, documentos, montos) |
| calendario_escolar | Inicio y fin de cuatrimestres, vacaciones y días no laborables 2026-2027 |
| bajas_cambio_carrera | Baja temporal, baja voluntaria y cambio de carrera |
| soporte_cuentas | Contraseña del SII y del correo institucional, estatus EPI |
| pagos_no_reflejados | Pagos que no aparecen, liberar o reactivar pagos, métodos de pago válidos |
| credencial | Reposición de credencial de estudiante |
| estacionamiento | Registro de automóviles para alumnos |
| posgrado | Maestrías (MADO, MIA, MISTA) y titulación de posgrado |
| educacion_continua | Diplomados y cursos de Educación Continua |
| evaluacion_asistencia | Parciales, ponderaciones, asistencia y justificantes |
| guia_asignatura | Qué son la guía y el plan de asignatura |
| tutorias_seguimiento | Tutor, problemas con profesores y a quién acudir |
| mapa_curricular | Materias por cuatrimestre (ejemplo completo de ITIID) y dónde consultar el mapa en el SII |
| fuera_de_tema | Preguntas que no son de la UPQ (incluye "pollo" como comida), responde con el fallback |

## Fuentes de la información

Las respuestas se tomaron del sitio oficial de la universidad, [upq.mx](https://www.upq.mx): secciones de Directorio, Filosofía, Historia y Servicios Estudiantiles, así como las convocatorias publicadas ahí (Reinscripción SD2026, Transporte Institucional SD2026, Titulación Licenciatura octubre 2026, Facturación y Comprobantes de Estudio), además del módulo de admisiones del [Sistema Integral](https://sistemaintegral.upq.edu.mx/admisiones.php). Los montos en pesos de 2026 (reinscripción, constancia y kárdex) y los nombres de las pestañas del SII (Pagos, Documentos, Becas, LE) se verificaron directamente en el SII con una cuenta de alumno. También se usaron documentos oficiales de la universidad: Preguntas Frecuentes de Servicios Estudiantiles, Calendario Escolar sep 2026 a ago 2027, rutas del transporte, avisos de reposición de credencial, liberación de pagos y estacionamiento, convocatoria de Beca Embajadores 2026, catálogo de Educación Continua 2026, folletos de posgrado, convocatoria de titulación de posgrado una guía y plan de asignatura de ITIID y el mapa curricular de ITIID consultado en el SII. Los costos están en UMA tal como los publica la universidad y las fechas corresponden a las convocatorias vigentes al momento de armar el corpus.
