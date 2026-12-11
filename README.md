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
| Agregar | Inserta la tarea en el montículo y en el árbol AVL |
| Actualizar | Modifica una tarea existente |
| Buscar por ID | Consulta el árbol AVL y selecciona la tarea en la tabla |
| Eliminar por ID | Quita la tarea de ambas estructuras |
| Completar la más prioritaria | Extrae la tarea más urgente del montículo y la quita también del AVL |
| Limpiar formulario | Vacía los campos |

La parte superior muestra la **tarea más urgente**. A la derecha, dos pestañas dibujan el **árbol AVL** (con la altura `h` de cada nodo) y el **montículo** (la raíz, la más urgente, tiene borde grueso). Los colores indican la prioridad.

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
| Eliminar por ID en el heap |