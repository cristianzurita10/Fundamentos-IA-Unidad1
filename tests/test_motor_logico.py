import pytest


SCRIPT = "05-logica-proposicional/motor_logico.py"


@pytest.fixture
def motor(cargar_modulo):
    return cargar_modulo(SCRIPT)


@pytest.mark.parametrize(
    ("formula", "clasificacion"),
    [
        ("p ∨ ¬p", "tautología"),
        ("p and not p", "contradicción"),
        ("p -> q", "contingencia"),
        ("verdadero", "tautología"),
        ("0", "contradicción"),
    ],
)
def test_clasificacion(motor, formula, clasificacion):
    assert motor.clasificar(motor.analizar(formula)) == clasificacion


def test_implicacion_precedencia_y_equivalencias(motor):
    analizar = motor.analizar
    assert motor.equivalentes(analizar("p -> q -> r"), analizar("p -> (q -> r)"))
    assert not motor.equivalentes(analizar("p -> q -> r"), analizar("(p -> q) -> r"))
    assert motor.equivalentes(analizar("p | q & r"), analizar("p | (q & r)"))
    assert motor.equivalentes(analizar("¬(p ∧ q)"), analizar("¬p ∨ ¬q"))
    assert motor.equivalentes(analizar("p ↔ q"), analizar("(p -> q) & (q -> p)"))
    assert not motor.equivalentes(analizar("p"), analizar("q"))


def test_tabla_variables_constantes_y_filas(motor):
    nombres, filas = motor.tabla_verdad(motor.analizar("q -> p"))
    assert nombres == ["p", "q"]
    assert list(filas) == [(False, False, True), (False, True, False), (True, False, True), (True, True, True)]
    nombres, filas = motor.tabla_verdad(motor.analizar("1"))
    assert nombres == []
    assert list(filas) == [(True,)]


@pytest.mark.parametrize("formula", ["", "(p | q", "p && q", "p q", "p + q", "p ->"])
def test_rechaza_sintaxis_invalida(motor, formula):
    with pytest.raises(motor.ErrorFormula, match="Columna"):
        motor.analizar(formula)


def test_rechaza_asignacion_incompleta(motor):
    with pytest.raises(motor.ErrorFormula, match="q"):
        motor.evaluar(motor.analizar("p -> q"), {"p": False})


def test_interfaz_de_terminal(ejecutar_python):
    tabla = ejecutar_python(SCRIPT, "p -> q", "--equivale", "!p | q")
    assert "Equivalentes: sí" in tabla.stdout
    assert "1 | 0 | 0 | 0" in tabla.stdout
    valor = ejecutar_python(SCRIPT, "p & !q", "--valores", "p=1", "q=0")
    assert "Resultado: 1" in valor.stdout
    error = ejecutar_python(SCRIPT, "p ->", check=False)
    assert error.returncode == 2
    assert "Columna" in error.stderr
