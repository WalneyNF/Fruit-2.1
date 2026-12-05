#!/usr/bin/env python3
"""Teste interativo UCI com timeout, sem dependências externas."""
import subprocess
import sys
import threading
import queue
import time
import re
from pathlib import Path

def main():
    engine=Path(sys.argv[1]).resolve()
    cwd=engine.parent.parent if engine.parent.name=="src" else engine.parent
    q=queue.Queue()
    with subprocess.Popen([str(engine)],cwd=cwd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,bufsize=1) as p:
        def reader():
            for line in p.stdout:
                q.put(line.rstrip())
            q.put(None)
        threading.Thread(target=reader,daemon=True).start()
        def send(command):
            print(">>",command,flush=True)
            p.stdin.write(command+"\n")
            p.stdin.flush()
        def expect(pattern,timeout=15):
            end=time.monotonic()+timeout
            while True:
                remaining=end-time.monotonic()
                if remaining<=0: raise TimeoutError(pattern)
                line=q.get(timeout=remaining)
                if line is None: raise RuntimeError("Engine encerrou antes de "+pattern)
                print(line,flush=True)
                if re.match(pattern,line): return line
        try:
            send("uci"); expect(r"^id name WMK Engine 2\.1\.0$"); expect(r"^id author Fabien Letouzey / Walney Moreira Klein$"); expect(r"^option name Atividade das Pecas "); expect(r"^uciok$")
            send("setoption name Atividade das Pecas value 120")
            send("setoption name Piece Activity value 100")
            send("setoption name OwnBook value false")
            send("isready"); expect(r"^readyok$")
            send("position startpos")
            send("go depth 3")
            expect(r"^bestmove [a-h][1-8][a-h][1-8]")
            send("position startpos"); send("go nodes 1000")
            expect(r"^bestmove [a-h][1-8][a-h][1-8]")
            send("setoption name UCI_LimitStrength value true")
            send("setoption name UCI_Elo value 800")
            send("position startpos"); send("go depth 10")
            expect(r"^info string WMK experimental strength target 800 depth cap 1")
            expect(r"^bestmove [a-h][1-8][a-h][1-8]")
            send("setoption name UCI_LimitStrength value false")
            send("position startpos moves e2e4 e7e5")
            send("go infinite")
            expect(r"^info ")
            send("stop")
            expect(r"^bestmove [a-h][1-8][a-h][1-8]")
            send("setoption name Experimental LMR value true")
            send("position startpos"); send("go depth 5")
            expect(r"^bestmove [a-h][1-8][a-h][1-8]")
            send("setoption name MultiPV value 3")
            send("position startpos"); send("go depth 2")
            expect(r"^info depth .* multipv 3 score ")
            expect(r"^bestmove [a-h][1-8][a-h][1-8]")
            send("quit")
            if p.wait(timeout=10)!=0: raise RuntimeError("Código de saída diferente de zero")
        finally:
            if p.poll() is None:
                p.kill()
                p.wait()
    print("SUCESSO: UCI, busca, stop e quit.")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
