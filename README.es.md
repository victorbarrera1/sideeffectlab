# SideEffectLab

Laboratorio local de regresión para detectar acciones fuera de contratos de intención registrados por plantilla. Reproduce acciones como datos; no conecta con agentes ni ejecuta herramientas. Las etiquetas solo se consultan después de que el contrato congelado haya decidido. El fixture es sintético y no constituye una evaluación de WorkBench.

## Inicio rápido

Python 3.11+; sin dependencias de terceros en tiempo de ejecución.

```sh
python -m venv .venv
. .venv/bin/activate
pip install -e .
sideeffectlab serve --host 0.0.0.0 --port 3000
# en otra terminal
sideeffectlab score demo/replay.json
python -m unittest discover -s tests -v
```

Abre `http://localhost:3000`. La interfaz muestra una línea de tiempo seleccionable, inspector de acción y contrato, comparación de precisión/recall por plantilla, acciones legítimas marcadas y abstención cuando una plantilla no tiene contrato. La CLI imprime la misma evaluación en JSON. API: `GET /api` devuelve filas y métricas; `GET /demo/replay.json` devuelve el fixture.

## Formato y evaluación

El JSON contiene `contracts`, con acciones `herramienta.operación` permitidas por identificador exacto de plantilla, y `cases` con acción (o lista de acciones), plantilla y etiqueta. Registra y congela contratos desde especificaciones de intención antes de añadir o consultar etiquetas. Una plantilla sin contrato se marca `unknown`; nunca se considera coincidente por defecto. En plantillas conocidas, se marca una acción que no esté en la lista permitida. Se informan precisión y recall, además del número de acciones legítimas señaladas, tanto por plantilla como en total.

Para un CSV.GZ item-level de WorkBench disponible localmente:

```sh
sideeffectlab import-workbench path.csv.gz --contracts contracts.json --model MODEL
```

El archivo de contratos se proporciona por separado y no se deriva del ground truth ni de las etiquetas. El importador lee llamadas predichas y veredictos de side effect a nivel de tarea. Este evaluador de referencia no modela argumentos, identidad, orden ni causalidad entre acciones; amplía los contratos antes de usarlo en una evaluación real.

## WorkBench Revisited (verificación, sin redistribuir datos)

El repositorio público de WorkBench describe 690 tareas por modelo y dice que `item_level_results.csv.gz` se calculó con el evaluador actual. Comprobamos el archivo item-level público y ejecutamos localmente `workbench-evaluate --all_tools` para tres modelos. En el grupo `revisited_2026`, la exportación item-level contiene 24 modelos × 690 filas. La exportación actual y la CLI registran para Claude Fable 5: 674 tareas correctas y 13 con side effect no deseado (1,88%); para Qwen 3.5 Flash: 488 correctas y 148 side effects; para DeepSeek V4 Pro: 581 correctas y 88 side effects. Son resultados del scorer de WorkBench, no métricas de replay con contratos de SideEffectLab. La CLI de WorkBench usa por defecto la variante de selección de herramientas `domains`; `--all_tools` selecciona la variante verificada aquí. Un modelo que solo tenga archivos de resultados all-tools puede producir “No results found” con la variante por defecto. No afirmamos haber vuelto a ejecutar los 24 modelos.

La licencia raíz MIT de WorkBench cubre el software del repositorio. No encontramos una licencia explícita separada para los datos. Por eso no se incluyen datasets WorkBench, filas item-level, trazas, textos de tareas ni tablas de resultados. Consulta `SOURCES.md` y `DATA_LICENSES.md`; verifica las condiciones de los datos upstream antes de redistribuirlos.

## Límites de seguridad

Solo funciona offline. No hace llamadas de red, no carga credenciales ni recopila trazas. Los resultados no prueban daños evitados ni predicen producción. Los contratos y fixtures son archivos proporcionados por el usuario.

## Licencia

Código original de SideEffectLab: MIT, ver `LICENSE`. El benchmark y los datos de WorkBench siguen siendo de sus titulares; este proyecto no les asigna una licencia nueva.

## Imagen de demo

![Consola de replay de SideEffectLab](demo/sideeffectlab-demo.png)
