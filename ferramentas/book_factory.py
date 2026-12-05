"""WMK Book Factory: PGN -> Polyglot. GPL-2.0-or-later."""
import argparse, collections, json, struct
from pathlib import Path
import chess
import chess.pgn
import chess.polyglot

def encode_move(board, move):
    target = move.to_square
    if board.is_castling(move):
        target = chess.square(7 if board.is_kingside_castling(move) else 0,
                              chess.square_rank(move.from_square))
    return target | (move.from_square << 6) | (((move.promotion or 1)-1) << 12)

def build(inputs, output, plies=24, minimum=1, player=None):
    if not 1 <= plies <= 100 or minimum < 1:
        raise ValueError("Limites invalidos.")
    output = Path(output)
    if output.exists():
        raise FileExistsError("Escolha um novo nome; nenhum livro sera sobrescrito.")
    if output.suffix.lower() != ".bin":
        raise ValueError("Use extensao .bin")
    counts = collections.Counter()
    accepted = skipped = 0
    for name in inputs:
        with open(name, encoding="utf-8-sig", errors="replace") as f:
            while (game := chess.pgn.read_game(f)) is not None:
                if game.errors or game.headers.get("Variant","Standard") != "Standard":
                    skipped += 1
                    continue
                board = game.board()
                if not board.is_valid() or board.chess960:
                    skipped += 1
                    continue
                sides = {c for c, tag in [(chess.WHITE,"White"),(chess.BLACK,"Black")]
                         if player is None or game.headers.get(tag,"").casefold() == player.casefold()}
                if not sides:
                    skipped += 1
                    continue
                accepted += 1
                for i, move in enumerate(game.mainline_moves()):
                    if i >= plies:
                        break
                    # Legacy Fruit book reader cannot decode promotions.
                    if board.turn in sides and not move.promotion:
                        counts[(chess.polyglot.zobrist_hash(board),encode_move(board,move))] += 1
                    board.push(move)
    entries = [(k,m,min(n,65535)) for (k,m),n in sorted(counts.items()) if n>=minimum]
    if not entries:
        raise ValueError("Nenhuma entrada; revise PGNs, jogador e filtros.")
    with output.open("xb") as f:
        for key,move,weight in entries:
            f.write(struct.pack(">QHHI",key,move,weight,0))
    return {"games":accepted,"skipped":skipped,"entries":len(entries),
            "positions":len({x[0] for x in entries}),"bytes":output.stat().st_size}

def inspect(path, fen):
    board=chess.Board(fen)
    if not board.is_valid():
        raise ValueError("FEN invalida")
    with chess.polyglot.open_reader(path) as reader:
        entries=list(reader.find_all(board))
    total=sum(e.weight for e in entries)
    return [{"uci":e.move.uci(),"san":board.san(e.move),"weight":e.weight,
             "probability":e.weight/total if total else 0} for e in entries]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="command",required=True)
    b=sub.add_parser("build");b.add_argument("pgn",nargs="+");b.add_argument("-o","--output",required=True)
    b.add_argument("--plies",type=int,default=24);b.add_argument("--minimum",type=int,default=1);b.add_argument("--player")
    i=sub.add_parser("inspect");i.add_argument("book");i.add_argument("--fen",default=chess.STARTING_FEN)
    a=p.parse_args()
    result=build(a.pgn,a.output,a.plies,a.minimum,a.player) if a.command=="build" else inspect(a.book,a.fen)
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=="__main__":
    main()
