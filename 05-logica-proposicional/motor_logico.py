"""Analiza y evalúa fórmulas proposicionales mediante tablas de verdad."""

from __future__ import annotations

import argparse
from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from itertools import product
import re


class ErrorFormula(ValueError):
    """La fórmula o la asignación de valores está incompleta o es inválida."""


@dataclass(frozen=True)
class Atomo:
    valor: bool | str


@dataclass(frozen=True)
class Negacion:
    operando: Formula


@dataclass(frozen=True)
class Binaria:
    operador: str
    izquierda: Formula
    derecha: Formula


Formula = Atomo | Negacion | Binaria

TOKEN = re.compile(r"<->|->|[¬∧∨→↔!&|()]|[A-Za-z_][A-Za-z_0-9]*|[01]|[^\s]")
IDENTIFICADOR = re.compile(r"[A-Za-z_][A-Za-z_0-9]*")
ALIAS = {
    "¬": "!", "not": "!",
    "∧": "&", "and": "&",
    "∨": "|", "or": "|",
    "→": "->", "↔": "<->",
    "true": "1", "verdadero": "1", "false": "0", "falso": "0",
}
PRECEDENCIA = {"<->": 1, "->": 2, "|": 3, "&": 4}


class Analizador:
    def __init__(self, texto: str):
        self.tokens = [
            (ALIAS.get(token[0].lower(), token[0]), token.start() + 1)
            for token in TOKEN.finditer(texto)
        ]
        self.tokens.append(("", len(texto) + 1))
        self.indice = 0

    @property
    def actual(self) -> str:
        return self.tokens[self.indice][0]

    def error(self, motivo: str) -> ErrorFormula:
        token, columna = self.tokens[self.indice]
        detalle = repr(token) if token else "fin de fórmula"
        return ErrorFormula(f"Columna {columna}: {motivo} (se encontró {detalle}).")

    def atomo(self) -> Formula:
        token = self.actual
        if token == "!":
            self.indice += 1
            return Negacion(self.atomo())
        if token == "(":
            self.indice += 1
            formula = self.expresion()
            if self.actual != ")":
                raise self.error("se esperaba ')'")
            self.indice += 1
            return formula
        if token in ("0", "1"):
            self.indice += 1
            return Atomo(token == "1")
        if IDENTIFICADOR.fullmatch(token):
            self.indice += 1
            return Atomo(token)
        raise self.error("se esperaba una proposición, un valor o '('")

    def expresion(self, precedencia_minima: int = 1) -> Formula:
        izquierda = self.atomo()
        while PRECEDENCIA.get(self.actual, 0) >= precedencia_minima:
            operador = self.actual
            self.indice += 1
            # La implicación agrupa a la derecha. Los demás operadores, a la izquierda.
            siguiente = PRECEDENCIA[operador] + (operador != "->")
            derecha = self.expresion(siguiente)
            izquierda = Binaria(operador, izquierda, derecha)
        return izquierda


def analizar(texto: str) -> Formula:
    analizador = Analizador(texto)
    formula = analizador.expresion()
    if analizador.actual:
        raise analizador.error("se esperaba el fin de la fórmula")
    return formula


def variables(formula: Formula) -> set[str]:
    match formula:
        case Atomo(str() as nombre):
            return {nombre}
        case Atomo():
            return set()
        case Negacion(operando):
            return variables(operando)
        case Binaria(_, izquierda, derecha):
            return variables(izquierda) | variables(derecha)
    raise TypeError("Tipo de fórmula desconocido.")


def _evaluar(formula: Formula, valores: Mapping[str, bool]) -> bool:
    match formula:
        case Atomo(bool() as valor):
            return valor
        case Atomo(nombre):
            return valores[nombre]
        case Negacion(operando):
            return not _evaluar(operando, valores)
        case Binaria(operador, izquierda, derecha):
            a = _evaluar(izquierda, valores)
            b = _evaluar(derecha, valores)
            match operador:
                case "&":
                    return a and b
                case "|":
                    return a or b
                case "->":
                    return (not a) or b
                case "<->":
                    return a == b
    raise TypeError("Tipo de fórmula u operador desconocido.")


def evaluar(formula: Formula, valores: Mapping[str, bool]) -> bool:
    faltantes = variables(formula) - valores.keys()
    if faltantes:
        raise ErrorFormula(f"Falta asignar valores a {', '.join(sorted(faltantes))}.")
    return _evaluar(formula, valores)


def tabla_verdad(*formulas: Formula) -> tuple[list[str], Iterator[tuple[bool, ...]]]:
    nombres = sorted(set().union(*(variables(formula) for formula in formulas)))

    def filas() -> Iterator[tuple[bool, ...]]:
        for valores in product((False, True), repeat=len(nombres)):
            asignacion = dict(zip(nombres, valores))
            yield valores + tuple(_evaluar(formula, asignacion) for formula in formulas)

    return nombres, filas()


def clasificar(formula: Formula) -> str:
    _, filas = tabla_verdad(formula)
    resultados = {fila[-1] for fila in filas}
    if resultados == {True}:
        return "tautología"
    if resultados == {False}:
        return "contradicción"
    return "contingencia"


def equivalentes(primera: Formula, segunda: Formula) -> bool:
    _, filas = tabla_verdad(primera, segunda)
    return all(fila[-2] == fila[-1] for fila in filas)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("formula", help="fórmula entre comillas, por ejemplo 'p -> q'")
    modo = parser.add_mutually_exclusive_group()
    modo.add_argument("--equivale", metavar="FORMULA", help="compara con otra fórmula")
    modo.add_argument("--valores", metavar="NOMBRE=0|1", nargs="+", help="evalúa una asignación")
    args = parser.parse_args()
    try:
        formula = analizar(args.formula)
        if args.valores:
            valores = {}
            for asignacion in args.valores:
                nombre, _, valor = asignacion.partition("=")
                if not IDENTIFICADOR.fullmatch(nombre) or valor not in ("0", "1"):
                    raise ErrorFormula(f"Asignación inválida: {asignacion!r}. Usa nombre=0 o nombre=1.")
                if nombre in valores:
                    raise ErrorFormula(f"Variable repetida: {nombre!r}.")
                valores[nombre] = valor == "1"
            print("Resultado:", int(evaluar(formula, valores)))
            return 0
        etiquetas = [args.formula]
        formulas = [formula]
        if args.equivale is not None:
            etiquetas.append(args.equivale)
            formulas.append(analizar(args.equivale))
        nombres, filas = tabla_verdad(*formulas)
        print(" | ".join(nombres + etiquetas))
        for fila in filas:
            print(" | ".join(str(int(valor)) for valor in fila))
        if len(formulas) == 2:
            print("Equivalentes:", "sí" if equivalentes(*formulas) else "no")
        else:
            print("Clasificación:", clasificar(formula))
    except ErrorFormula as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
