# rpa-demo-python

Bot de ejemplo en Python que valida facturas de un CSV y genera un reporte,
con buenas practicas de un proyecto RPA en equipo.

## Que muestra
- **Logs estructurados en JSON** con `run_id`, `service`, `env` y `version`, listos para Datadog.
- **Errores de negocio separados**: las facturas invalidas se rechazan con motivo, sin cortar la corrida.
- **Secretos fuera del codigo**: la credencial se lee de `BOT_API_TOKEN` (variable de entorno o GitHub Secrets).
- **Pipeline CI/CD** en GitHub Actions:
  1. Lint con `ruff`
  2. Tests con `pytest`
  3. Escaneo de secretos con `gitleaks`
  4. Deploy simulado a DEV
  5. Deploy simulado a PROD con aprobacion manual (environment `prod`)
- **Versionado** con tags SemVer (`v1.0.0`).

## Como correrlo
```bash
pip install -r requirements.txt
python bot.py      # genera output/reporte.csv
pytest -v          # corre los tests
```
