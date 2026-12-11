# Gestor de tareas con montículo y árbol AVL

Proyecto final de **Análisis y Diseño de Algoritmos 1 (ADA1)**, Universidad del Valle.

Aplicación de escritorio para gestionar tareas pendientes. Un **montículo binario** (cola de prioridad) entrega siempre la tarea más urgente, y un **árbol AVL** indexa las tareas por su identificador único para buscarlas, insertarlas y eliminarlas en tiempo O(log n).

## Integrantes

| Nombre | Código |
|---|---|
| Maria Alejandra Pizarro Sarria | 2519474-2724 |
| Alejandro Valencia Sandoval | 2515411-2724 |

## Requisitos

- Python 3 con Tkinter (la interfaz gráfica). En Windows, Tkinter viene incluido con el instalador oficial de Python. En Linux puede requerir `sudo apt install python3-tk`.
- No hay dependencias externas: solo se usa la biblioteca estándar.
- Probado con Python 3.13 en Windows.

## Cómo ejecutar el programa

Desde la raíz del repositorio:

```powershell
git clone https://github.com/AlejandroVS-code/ProyetoADA_AVS_MAPS.git
cd ProyetoADA_AVS_MAPS
git checkout main
py main.py
```

En Linux o macOS se usa `python3 main.py` en lugar de `py main.py`.

## Cómo usar la aplicación

Cada tarea tiene un **ID único**, una **descripción**, una **prioridad** (Baja, Media o Alta) y una **fecha de vencimiento** (formato `AAAA-MM-DD`).

| Botón | Qué hace |
|---|---|
| Agregar tarea | Inserta la tarea en el montículo y en el árbol AVL |
| Actualizar | Modifica una tarea existente |
| Buscar (junto al ID) | Consulta el árbol AVL y selecciona la tarea en la tabla |
| Eliminar | Quita la tarea de ambas estructuras |
| Marcar como completada | Extrae la tarea más urgente del montículo y la quita también del AVL |
| Limpiar formulario | Vacía los campos (también con la tecla Esc) |

El panel superior derecho muestra la **siguiente tarea** (la más urgente). Debajo hay tres pestañas: **Tareas** (la tabla), **Árbol AVL** (con la altura `h` de cada nodo) y **Montículo** (la raíz, la más urgente, lleva un aro de color). Los colores indican la prioridad. En los campos de texto, `Enter` busca (en ID) o agrega (en descripción y fecha).

### Criterio de prioridad

Sale primero la tarea de **mayor prioridad**; si empatan, la que **vence antes**; si vuelven a empatar, la de **ID menor**.

## Estructura del proyecto

```
main.py              Punto de entrada: conecta las piezas y abre la ventana
src/
  tarea.py           Modelo de datos (Tarea, Prioridad)
  heap.py            Montículo binario de prioridad
  avl.py             Árbol AVL indexado por ID, con rotaciones
  gestor.py          Mantiene sincronizados el montículo y el árbol AVL
  gui/
    app.py           Ventana principal (Tkinter)
    tema.py          Colores, tipografía y estilos de la interfaz
    dibujo.py        Dibujo del AVL y del montículo en el Canvas
tests/
  test_heap.py       Pruebas del montículo
  test_gestor.py     Pruebas del gestor (sincronía heap + AVL)
  test_avl.py        Pruebas del árbol AVL (incluye la prueba de tiempos de búsqueda)
```

La interfaz solo llama al gestor para modificar datos y únicamente **lee** las estructuras para dibujarlas.

## Decisiones de diseño

| Decisión | Qué elegimos | Por qué |
|---|---|---|
| Lenguaje | Python | Elección del grupo |
| Interfaz | Tkinter | Viene con Python y su `Canvas` sirve para dibujar el árbol y el heap |
| Orden de prioridad | Mayor prioridad primero; si empatan, vence antes; si vuelven a empatar, ID menor | El enunciado no dice cómo desempatar; esta regla la decidimos nosotros |
| Heap | Min-heap sobre la clave `(-prioridad, vencimiento, id)` | Con esa clave la raíz es siempre la tarea más urgente |
| Eliminar por ID en el heap | Diccionario `id -> posición` dentro del heap | Un heap normal no permite buscar un elemento; así se elimina por ID sin recorrer todo |
| Índice | Árbol AVL con el ID como clave | Garantiza búsqueda, inserción y eliminación en O(log n) |
| Rebalanceo del AVL | Se corrige al regresar de la recursión, con rotaciones simples y dobles | Solo cambian de altura los nodos del camino modificado |
| Eliminación en el AVL | Un nodo con dos hijos se reemplaza por su sucesor inorden | El sucesor tiene a lo sumo un hijo, lo que simplifica el borrado |
| ID duplicado | Lanza `ValueError` y no modifica nada | Evita que heap y AVL queden desincronizados |
| ID inexistente al eliminar | Lanza `KeyError` | Distingue el error de una eliminación exitosa |
| Sincronización | Solo `GestorTareas` modifica las dos estructuras | Un único punto que las mantiene consistentes |
| GUI | Solo llama al gestor para modificar y **solo lee** las estructuras para dibujarlas | Separa la lógica de la interfaz |
| Dibujo del AVL | La columna de cada nodo es su posición en el recorrido inorden | Los nodos no se solapan y las líneas no se cruzan |

## Pruebas

Desde la raíz del repositorio:

```powershell
py -m unittest discover -s tests -t .
```

Son **41 pruebas**. Cubren el montículo (orden de extracción y propiedad del heap), el gestor (sincronía entre ambas estructuras) y el AVL: las cuatro rotaciones, la eliminación en todos sus casos, la búsqueda y el equilibrio ante secuencias desbalanceadas.

### Prueba de indexación: tiempos de búsqueda

El enunciado pide confirmar que la búsqueda en el AVL es eficiente. La prueba `test_tiempo_de_busqueda_crece_muy_poco`, dentro de `tests/test_avl.py`, mide el tiempo promedio de una búsqueda con 1 000 y con 100 000 tareas y exige que el tiempo crezca muy poco. Para verla y mostrar los tiempos:

```powershell
py -m unittest tests.test_avl.TestAVL.test_tiempo_de_busqueda_crece_muy_poco
```

Con 100 veces más tareas, buscar tardó entre 1.4 y 4.0 veces más en cuatro corridas (Windows, Python 3.13), cuando la teoría para un árbol equilibrado predice cerca de 1.7. Con una búsqueda lineal tardaría unas 100 veces más. Como los tiempos absolutos dependen del computador, la prueba compara esa razón y no un valor fijo.

## División del trabajo

- **Montículo, modelo, gestor e interfaz** (`tarea.py`, `heap.py`, `gestor.py`, `gui/app.py`): Alejandro Valencia Sandoval.
- **Árbol AVL, dibujo, punto de entrada y documentación** (`avl.py`, `gui/dibujo.py`, `main.py`, `README.md`): Maria Alejandra Pizarro Sarria.