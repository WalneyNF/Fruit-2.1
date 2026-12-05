"""WMK Engine API — GPL-2.0-or-later. Walney Moreira Klein.
Local HTTP bridge; one isolated UCI process per request.
"""
import os, secrets, threading, time, json
from pathlib import Path
from contextlib import contextmanager
import chess
import chess.engine
from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, ConfigDict, StrictInt, StrictBool, StrictStr

ROOT = Path(__file__).resolve().parent.parent
EXE = Path(os.getenv("WMK_ENGINE", str(ROOT / "wmk-engine.exe"))).resolve()
if not EXE.is_file() and not os.getenv("WMK_ENGINE"):
    EXE = ROOT / "src" / "wmk-engine.exe"
TOKEN = os.getenv("WMK_TOKEN") or secrets.token_urlsafe(24)
LOCK = threading.BoundedSemaphore(1)
app = FastAPI(title="WMK Engine API", version="2.0.0", description="Ponte local HTTP/JSON para WMK Engine UCI.")
START = chess.STARTING_FEN

class Position(BaseModel):
    model_config = ConfigDict(extra="forbid")
    fen: str = Field(default=START, max_length=120)
    moves: list[str] = Field(default_factory=list, max_length=400)

class Level(BaseModel):
    model_config = ConfigDict(extra="forbid")
    mode: str = Field(default="time_per_move")
    depth: int = Field(default=8, ge=1, le=64)
    time_ms: int = Field(default=5000, ge=50, le=3600000)
    nodes: int = Field(default=100000, ge=1, le=1000000000)
    mate: int = Field(default=3, ge=1, le=32)
    white_time_ms: int = Field(default=180000, ge=1, le=86400000)
    black_time_ms: int = Field(default=180000, ge=1, le=86400000)
    white_increment_ms: int = Field(default=0, ge=0, le=3600000)
    black_increment_ms: int = Field(default=0, ge=0, le=3600000)
    moves_to_go: int = Field(default=40, ge=1, le=1000)

class Analysis(Position):
    depth: int = Field(default=8, ge=1, le=64)
    time_ms: int | None = Field(default=5000, ge=50, le=3600000)
    level: Level | None = None
    options: dict[str, StrictInt | StrictBool | StrictStr] = Field(default_factory=dict, max_length=40)
    multipv: int = Field(default=1, ge=1, le=10)

def auth(request: Request):
    if not secrets.compare_digest(request.headers.get("authorization", "").encode(), ("Bearer " + TOKEN).encode()):
        raise HTTPException(401, "Token invalido ou ausente.")

def board_of(p):
    try:
        b = chess.Board(p.fen)
        if not b.is_valid():
            raise ValueError("FEN ilegal")
        for m in p.moves:
            b.push_uci(m)
        return b
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc

@contextmanager
def engine_of():
    if not LOCK.acquire(blocking=False):
        raise HTTPException(429, "Engine ocupada; tente novamente.")
    eng = None
    try:
        if not EXE.is_file():
            raise HTTPException(503, "Executavel nao encontrado: configure WMK_ENGINE.")
        eng = chess.engine.SimpleEngine.popen_uci(str(EXE), cwd=str(EXE.parent), timeout=5)
        yield eng
    except (chess.engine.EngineError, TimeoutError, OSError) as exc:
        raise HTTPException(502, "Falha UCI: " + str(exc)) from exc
    finally:
        try:
            if eng:
                eng.close()
        finally:
            LOCK.release()

def option_schema(eng):
    return [{"name": n, "type": o.type, "default": o.default, "min": o.min, "max": o.max,
             "choices": o.var or [], "managed": o.is_managed()} for n,o in eng.options.items()]

def configure(eng, settings):
    opts = {"Hash": 64, "OwnBook": False, **settings}
    for n,v in opts.items():
        if n not in eng.options:
            raise HTTPException(422, "Opcao desconhecida: " + n)
        o = eng.options[n]
        if o.type == "spin" and (type(v) is not int or not o.min <= v <= o.max):
            raise HTTPException(422, "Valor fora dos limites: " + n)
        if n == "Hash" and v > 128:
            raise HTTPException(422, "Limite local da API: Hash 128 MB.")
        if o.type == "check" and type(v) is not bool:
            raise HTTPException(422, "Use true ou false: " + n)
        if o.type == "combo" and v not in o.var:
            raise HTTPException(422, "Escolha invalida: " + n)
        if o.type == "string":
            if not isinstance(v,str) or any(c in v for c in "\r\n\0"):
                raise HTTPException(422, "Texto invalido.")
            if n in ("BookFile", "GuideBookFile") and not (n == "GuideBookFile" and v == ""):
                # Deliberately restrict web requests to existing local .bin books beside engine.
                if Path(v).name != v or "/" in v or "\\" in v or not v.lower().endswith(".bin") or not (EXE.parent / v).is_file():
                    raise HTTPException(422, "BookFile deve ser um .bin existente na pasta da engine.")
        if n == "Ponder":
            # python-chess manages Ponder internally; analyse is not a pondering game.
            continue
        if o.is_managed():
            raise HTTPException(422, "Opcao gerenciada pela biblioteca: " + n)
    eng.configure({n:v for n,v in opts.items() if n != "Ponder"})
    if opts.get("OwnBook") and not (EXE.parent / opts.get("BookFile", "book_small.bin")).is_file():
        raise HTTPException(422, "Livro nao encontrado.")
    return opts

@app.get("/")
def home():
    return FileResponse(ROOT / "api" / "web" / "index.html")

@app.get("/levels")
def levels_page():
    return FileResponse(ROOT / "api" / "web" / "levels.html")

@app.get("/studio")
def studio():
    return FileResponse(ROOT / "api/web/studio.html")

@app.get("/wmk-sdk.js")
def sdk():
    return FileResponse(ROOT / "api/web/wmk-sdk.js", media_type="text/javascript")

@app.get("/logo.png")
def logo():
    return FileResponse(ROOT / "wmk_engine_logo.png")

@app.get("/api/v1/health")
def health():
    return {"api":"2.0.0","engine_exists":EXE.is_file(),"local":True}

@app.get("/api/v1/options", dependencies=[Depends(auth)])
def options():
    with engine_of() as eng:
        return {"engine":eng.id,"options":option_schema(eng)}

@app.post("/api/v1/validate-fen", dependencies=[Depends(auth)])
def validate(p: Position):
    b = board_of(p)
    return {"valid":True,"fen":b.fen(),"turn":"white" if b.turn else "black",
            "legal_moves":[{"uci":m.uci(),"san":b.san(m)} for m in b.legal_moves],
            "check":b.is_check(),"game_over":b.is_game_over()}

@app.post("/api/v1/analyze", dependencies=[Depends(auth)])
@app.post("/api/v1/bestmove", dependencies=[Depends(auth)])
def analyze(p: Analysis):
    b = board_of(p)
    if b.is_game_over():
        return {"fen":b.fen(),"game_over":True,"bestmove":None,"result":b.result()}
    with engine_of() as eng:
        opts = configure(eng,p.options)
        lv = p.level
        if lv is None:
            limit = chess.engine.Limit(depth=p.depth, time=(p.time_ms or 5000)/1000)
        elif lv.mode == "depth":
            limit = chess.engine.Limit(depth=lv.depth)
        elif lv.mode == "time_per_move":
            limit = chess.engine.Limit(time=lv.time_ms/1000)
        elif lv.mode == "nodes":
            limit = chess.engine.Limit(nodes=lv.nodes)
        elif lv.mode == "mate":
            limit = chess.engine.Limit(mate=lv.mate)
        elif lv.mode == "blitz":
            limit = chess.engine.Limit(white_clock=lv.white_time_ms/1000, black_clock=lv.black_time_ms/1000, white_inc=lv.white_increment_ms/1000, black_inc=lv.black_increment_ms/1000, remaining_moves=lv.moves_to_go)
        else:
            raise HTTPException(422, "Modo inválido. Busca infinita exige sessão UCI persistente e comando stop.")
        # Bound every HTTP request, including depth/nodes modes.
        limit.time = min(limit.time if limit.time is not None else 5.0, 60.0)
        t = time.monotonic()
        if p.multipv > 1:
            if "MultiPV" not in eng.options: raise HTTPException(422, "Engine sem MultiPV")
            with eng.analysis(b, limit, multipv=p.multipv) as running:
                result = running.wait()
                lines = running.multipv
            info = lines[0] if lines else {}
        else:
            with eng.analysis(b, limit) as running:
                result = running.wait()
                info = running.info
            lines = [info]
        best = result.move
        if best is None or best not in b.legal_moves: raise HTTPException(502, "Engine sem bestmove legal")
        elapsed = round((time.monotonic()-t)*1000)
        pv = info.get("pv",[])
        score = info.get("score")
        white = score.white() if score else None
        stm = score.pov(b.turn) if score else None
        nodes = info.get("nodes")
        return {"schema":"wmk.analysis.v1","engine":eng.id,"fen":b.fen(),"level":lv.model_dump() if lv else {"mode":"legacy_depth_and_time","depth":p.depth,"time_ms":p.time_ms},
            "options":opts,"ponder_applied":False,"depth":info.get("depth"),"seldepth":info.get("seldepth"),
            "bestmove":best.uci(),"bestmove_san":b.san(best),
            "bestmove_source":"uci_bestmove","variations":[{"pv":[m.uci() for m in x.get("pv",[])],"depth":x.get("depth"),"score":str(x.get("score",""))} for x in lines],"pv":[m.uci() for m in pv],"pv_san":b.variation_san(pv),
            "score":{"white_cp":white.score() if white else None,"white_mate":white.mate() if white else None,
                     "stm_cp":stm.score() if stm else None,"stm_mate":stm.mate() if stm else None,
                     "lowerbound":info.get("lowerbound",False),"upperbound":info.get("upperbound",False)},
            "nodes":nodes,"nps":info.get("nps"),"time_ms":round(info["time"]*1000) if "time" in info else None,
            "elapsed_ms":elapsed,"hashfull":info.get("hashfull"),
            "possible_book":bool(opts.get("OwnBook") and nodes==0),
            "legal_moves":b.legal_moves.count()}

@app.post("/api/v1/test-options", dependencies=[Depends(auth)])
def test_options(p: Analysis):
    # Validates all supplied values and performs a short real search with them.
    p.depth = min(p.depth,3)
    p.level = Level(mode="depth", depth=p.depth)
    p.time_ms = 1000
    result = analyze(p)
    return {"test":"configuration_and_search","result":result,
            "note":"Aceitacao e busca nao comprovam efeito individual nem ganho de Elo. Ponder nao e aplicado em analyse."}

if __name__ == "__main__":
    import uvicorn
    print("WMK API: http://127.0.0.1:8788")
    print("Token local:", TOKEN, flush=True)
    uvicorn.run(app, host="127.0.0.1", port=8788)
