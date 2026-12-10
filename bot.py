"""Bot demo: valida facturas de un CSV y genera un reporte.

Simula un proceso RPA: lee la entrada, procesa item por item,
separa errores de negocio y deja logs estructurados (JSON) con un run_id.
"""

import csv
import json
import logging
import os
import sys
import time
import uuid
from pathlib import Path

SERVICE = "bot-facturas"
VERSION = "1.0.0"
ENV = os.getenv("BOT_ENV", "dev")


class JsonFormatter(logging.Formatter):
    """Escribe cada log como una linea JSON, listo para Datadog."""

    def format(self, record):
        data = {
            "timestamp": self.formatTime(record, "%Y-%m-%dT%H:%M:%S"),
            "level": record.levelname,
            "service": SERVICE,
            "env": ENV,
            "version": VERSION,
            "message": record.getMessage(),
        }
        data.update(getattr(record, "extra_data", {}))
        return json.dumps(data, ensure_ascii=False)


def get_logger():
    logger = logging.getLogger(SERVICE)
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JsonFormatter())
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    return logger


def log(logger, level, message, **extra):
    logger.log(level, message, extra={"extra_data": extra})


def validate_invoice(row):
    """Devuelve None si la factura es valida, o el motivo del rechazo."""
    if not row.get("numero"):
        return "falta numero de factura"
    if not row.get("cuit") or len(row["cuit"].replace("-", "")) != 11:
        return "CUIT invalido"
    try:
        amount = float(row.get("monto", ""))
    except ValueError:
        return "monto no numerico"
    if amount <= 0:
        return "monto debe ser mayor a cero"
    return None


def process(rows):
    """Procesa las facturas y devuelve (ok, rechazadas)."""
    ok, rejected = [], []
    for row in rows:
        reason = validate_invoice(row)
        if reason:
            rejected.append({**row, "motivo": reason})
        else:
            ok.append(row)
    return ok, rejected


def run(input_path, output_path):
    logger = get_logger()
    run_id = uuid.uuid4().hex[:8]
    start = time.time()

    # La credencial se lee de una variable de entorno, nunca del codigo.
    token = os.getenv("BOT_API_TOKEN")
    if not token:
        log(logger, logging.WARNING, "BOT_API_TOKEN no definido, modo demo", run_id=run_id)

    with open(input_path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    log(logger, logging.INFO, "Inicio de corrida", run_id=run_id, items_total=len(rows))

    ok, rejected = process(rows)
    for item in rejected:
        log(logger, logging.WARNING, "Factura rechazada",
            run_id=run_id, numero=item.get("numero"), motivo=item["motivo"])

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["numero", "cuit", "monto", "estado", "motivo"])
        writer.writeheader()
        for item in ok:
            writer.writerow({**item, "estado": "OK", "motivo": ""})
        for item in rejected:
            writer.writerow({**item, "estado": "RECHAZADA"})

    log(logger, logging.INFO, "Fin de corrida", run_id=run_id,
        items_ok=len(ok), items_rechazados=len(rejected),
        duracion_seg=round(time.time() - start, 2), estado="completado")
    return ok, rejected


if __name__ == "__main__":
    run("data/facturas.csv", "output/reporte.csv")
