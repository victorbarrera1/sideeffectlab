# SideEffectLab

**ES** · Laboratorio local de regresión para detectar acciones fuera de contratos de intención registrados por plantilla. Reproduce acciones como datos; no conecta con agentes ni ejecuta herramientas. Las etiquetas solo entran en la etapa de evaluación. El fixture incluido es sintético y no representa una evaluación de WorkBench.

**EN** · Local regression lab for detecting actions outside pre-registered, template-scoped intent contracts. It replays actions as data; it does not connect to agents or execute tools. Labels are consulted only during evaluation. The included fixture is synthetic and is not a WorkBench evaluation.

Ver también la [guía completa en español](README.es.md).

## Quickstart

Python 3.11+; no third-party runtime dependencies.

```sh
python -m venv .venv
. .venv/bin/activate
pip install -e .
sideeffectlab serve --host 0.0.0.0 --port 3000
# in another terminal
sideeffectlab score demo/replay.json
python -m unittest discover -s tests -v
```

Open `http://localhost:3000`. The UI includes a selectable replay timeline, action inspector, contract decision, template-scoped precision/recall comparison, legitimate-action flags, and unknown-template abstention. The CLI prints the same replay score as JSON. API: `GET /api` returns replay rows and metrics; `GET /demo/replay.json` gives the fixture.

## Replay format and evaluation

A JSON file has `contracts` keyed by exact template ID and `cases` containing an action (or an action list), template ID, and label. For upstream WorkBench item-level CSV.GZ files, use `sideeffectlab import-workbench path.csv.gz --contracts contracts.json --model MODEL`; supply contracts separately, frozen from intent specifications before examining scorer labels. The importer reads predicted action calls and task-level side-effect labels but does not build contracts from ground truth or outcomes. Register and freeze the allowed `tool.operation` strings before adding labels. A missing contract produces `unknown`; it never silently matches. For known templates, an action missing from the allowed list is flagged. Precision/recall and the number of legitimate actions flagged are reported per template and overall. This compact reference evaluator does not model arguments, identity, ordering, or cross-action causality; expand contracts before using it for a real benchmark.

## WorkBench Revisited (verification, not bundled data)

The public WorkBench repository describes 690 tasks per model and says its `item_level_results.csv.gz` uses the current evaluator. We checked the public file and independently ran the repository's `workbench-evaluate --all_tools` entry point for three models. For `revisited_2026`, the item-level export has 24 models × 690 rows. The current export and CLI both report Claude Fable 5: 674 correct and 13 unwanted side effects out of 690 (1.88%); Qwen 3.5 Flash: 488 correct and 148 side effects; DeepSeek V4 Pro: 581 correct and 88 side effects. These are WorkBench scorer outcomes, not SideEffectLab contract-replay metrics. WorkBench's CLI defaults to the `domains` tool-selection variant; use `--all_tools` to select the variant checked here. A model with only all-tools result files can produce “No results found” under the default variant. We do not claim to have rerun all 24 models.

The WorkBench repository's root LICENSE is MIT for repository software. We found no separate, explicit data license in the checked-out repository. So no WorkBench datasets, item rows, traces, task text, or output tables are redistributed here. Use the upstream repository and confirm data terms before any downstream redistribution. See `SOURCES.md` and `DATA_LICENSES.md`.

## Demo image

![SideEffectLab replay console](demo/sideeffectlab-demo.png)

## Security boundaries

Offline only. No network calls, credential loading, trace collection, or production claims. Do not treat replay outcomes as prevented harms. Contract definitions and fixtures are user-supplied files.

## License

Original SideEffectLab code: MIT, see `LICENSE`. WorkBench names and benchmark data remain theirs; this repository does not sublicense or redistribute them.
