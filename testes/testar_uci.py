#!/usr/bin/env python3
"""Teste básico de inicialização e protocolo UCI da Fruit 2.1.

Uso:
    python testes/testar_uci.py src/fruit-wmk.exe
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def main() -> int:
    if len(sys.argv) != 2:
        print("Uso: python testes/testar_uci.py CAMINHO_DA_ENGINE")
        return 2

    engine = Path(sys.argv[1]).resolve()
    if not engine.is_file():
        print(f"ERRO: executável não encontrado: {engine}")
        return 2

    commands = "\n".join(
        [
            "uci",
            "isready",
            "position startpos",
            "go depth 3",
            "quit",
            "",
        ]
    )

    try:
        result = subprocess.run(
            [str(engine)],
            input=commands,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            cwd=str(engine.parent.parent if engine.parent.name.lower() == "src" else engine.parent),
            timeout=30,
            check=False,
        )
    except subprocess.TimeoutExpired:
        print("FALHA: a engine excedeu 30 segundos no teste UCI.")
        return 1
    except OSError as exc:
        print(f"FALHA ao iniciar a engine: {exc}")
        return 1

    output = result.stdout or ""
    required = ("uciok", "readyok", "bestmove ")
    missing = [token for token in required if token not in output]

    print(output)
    if result.returncode != 0:
        print(f"FALHA: processo terminou com código {result.returncode}.")
        return 1
    if missing:
        print("FALHA: respostas UCI ausentes: " + ", ".join(missing))
        return 1

    print("SUCESSO: inicialização, handshake UCI e busca de profundidade 3.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
