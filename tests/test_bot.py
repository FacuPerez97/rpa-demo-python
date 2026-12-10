from bot import process, validate_invoice


def test_factura_valida():
    row = {"numero": "A-001", "cuit": "20-12345678-9", "monto": "1500.50"}
    assert validate_invoice(row) is None


def test_cuit_invalido():
    row = {"numero": "A-002", "cuit": "123", "monto": "100"}
    assert validate_invoice(row) == "CUIT invalido"


def test_monto_negativo():
    row = {"numero": "A-003", "cuit": "20-12345678-9", "monto": "-5"}
    assert validate_invoice(row) == "monto debe ser mayor a cero"


def test_process_separa_ok_y_rechazadas():
    rows = [
        {"numero": "A-001", "cuit": "20-12345678-9", "monto": "100"},
        {"numero": "", "cuit": "20-12345678-9", "monto": "100"},
    ]
    ok, rejected = process(rows)
    assert len(ok) == 1
    assert len(rejected) == 1
