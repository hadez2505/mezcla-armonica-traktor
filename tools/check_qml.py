#!/usr/bin/env python3
"""Validador estructural de QML/JS para el mod de Traktor (T3).

Reemplaza al validador en Node del repo del mod: mismo propósito, sin dependencias
y sin ejecutar código de terceros.

Qué prueba: que un archivo NO puede compilar (delimitadores, strings y comentarios
desbalanceados). Qué NO prueba: que un archivo SÍ compila — errores semánticos,
propiedades inexistentes o imports malos sólo los ve Traktor.

Uso:  python3 tools/check_qml.py <carpeta>
Sale 0 si no encontró fallas estructurales, 1 si encontró (o si no hay archivos).
"""
import os
import sys

OPENERS = {"{": "}", "[": "]", "(": ")"}
CLOSERS = {"}": "{", "]": "[", ")": "("}
# Un "/" después de esto termina una expresión, así que divide; en otro lugar abre regex.
DIVISION_FOLLOWS = set("$)]}") | set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_")
REGEX_KEYWORDS = ("return", "typeof", "instanceof", "in", "of", "new", "delete",
                  "void", "case", "do", "else", "yield", "await")


def check(source):
    """Devuelve [(linea, mensaje)] de fallas estructurales."""
    errors = []
    stack = []          # [(char, línea)]
    i, n, line = 0, len(source), 1
    prev_sig = ""       # último carácter significativo antes de la posición actual
    tail = ""           # cola de texto significativo, para detectar palabras clave

    while i < n:
        c = source[i]
        nxt = source[i + 1] if i + 1 < n else ""

        # --- comentarios ---
        if c == "/" and nxt == "/":
            j = source.find("\n", i)
            i = n if j < 0 else j
            continue
        if c == "/" and nxt == "*":
            j = source.find("*/", i + 2)
            if j < 0:
                errors.append((line, "comentario sin cerrar"))
                return errors
            line += source.count("\n", i, j)
            i = j + 2
            continue

        # --- strings ---
        if c in "\"'`":
            quote, start_line = c, line
            j = i + 1
            while j < n:
                if source[j] == "\\":
                    j += 2
                    continue
                if source[j] == quote:
                    break
                if source[j] == "\n":
                    if quote != "`":       # un string normal no cruza de línea
                        errors.append((start_line, "string sin cerrar"))
                        return errors
                    line += 1
                j += 1
            else:
                errors.append((start_line, "string sin cerrar"))
                return errors
            i = j + 1
            prev_sig, tail = quote, ""
            continue

        # --- regex (sólo si el contexto lo permite) ---
        if c == "/":
            tail_text = tail.strip() or ""
            last_word = tail_text.split()[-1] if tail_text else ""
            opens_regex = (
                prev_sig in ("", "(", ",", "=", ":", "[", "!", "&", "|", "?", "{", "}", ";", "+", "-", "*", "%", "<", ">")
                or last_word in REGEX_KEYWORDS
            )
            if opens_regex:
                j = i + 1
                in_class = False
                while j < n:
                    if source[j] == "\\":
                        j += 2
                        continue
                    if source[j] == "[":
                        in_class = True
                    elif source[j] == "]":
                        in_class = False
                    elif source[j] == "/" and not in_class:
                        break
                    elif source[j] == "\n":
                        errors.append((line, "regex sin cerrar"))
                        return errors
                    j += 1
                else:
                    errors.append((line, "regex sin cerrar"))
                    return errors
                i = j + 1
                prev_sig, tail = "/", ""
                continue

        # --- delimitadores ---
        if c in OPENERS:
            stack.append((c, line))
        elif c in CLOSERS:
            if not stack:
                errors.append((line, f"cierre '{c}' sin apertura"))
            else:
                opener, oline = stack.pop()
                if opener != CLOSERS[c]:
                    errors.append((line, f"'{opener}' de la línea {oline} cerrado con '{c}'"))
        elif c == "\n":
            line += 1

        if not c.isspace():
            prev_sig = c
            tail = (tail + c)[-64:]
        i += 1

    for opener, oline in stack:
        errors.append((oline, f"'{opener}' sin cerrar"))
    return sorted(errors)


def main(argv):
    if len(argv) != 2:
        print(__doc__.strip().splitlines()[0])
        return 2
    root = argv[1]
    if not os.path.isdir(root):
        print(f"no es una carpeta: {root}")
        return 2

    files, failures = [], 0
    for base, _, names in os.walk(root):
        for name in sorted(names):
            if not name.lower().endswith((".qml", ".js")):
                continue
            path = os.path.join(base, name)
            rel = os.path.relpath(path, root)
            files.append(rel)
            with open(path, encoding="utf-8", errors="replace") as fh:
                errs = check(fh.read())
            for line, msg in errs:
                failures += 1
                print(f"  {rel}:{line}: {msg}")

    if not files:
        print("no encontré archivos .qml ni .js")
        return 1
    if failures:
        print(f"{failures} falla(s) estructural(es) en {len(files)} archivo(s)")
        return 1
    print(f"checked {len(files)} files, no structural faults")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
