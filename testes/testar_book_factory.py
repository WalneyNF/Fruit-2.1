import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from ferramentas.book_factory import build,inspect
import chess
class BookTest(unittest.TestCase):
    def test_book(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"a.pgn";b=Path(d)/"a.bin"
            p.write_text('[White "A"]\n[Black "B"]\n[Result "1-0"]\n\n1. e4 e5 2. Nf3 Nc6 1-0\n',encoding="utf-8")
            r=build([p],b,4)
            self.assertEqual(r["entries"],4)
            self.assertEqual(inspect(b,chess.STARTING_FEN)[0]["uci"],"e2e4")
            self.assertEqual(b.stat().st_size,64)
            with self.assertRaises(FileExistsError): build([p],b)
    def test_player(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"a.pgn";b=Path(d)/"a.bin"
            p.write_text('[White "A"]\n[Black "B"]\n\n1. e4 e5 2. Nf3 Nc6 *\n',encoding="utf-8")
            self.assertEqual(build([p],b,4,player="B")["entries"],2)
            self.assertEqual(inspect(b,chess.STARTING_FEN),[])
            board=chess.Board();board.push_uci("e2e4")
            self.assertEqual(inspect(b,board.fen())[0]["uci"],"e7e5")
if __name__=="__main__": unittest.main()
