"""Integration tests using the actual compiled WMK executable."""
import os, sys, unittest
from pathlib import Path
root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root))
os.environ.setdefault("WMK_ENGINE",str(root/"src"/"wmk-engine.exe"))
from api import server
from fastapi.testclient import TestClient

class TestAPI(unittest.TestCase):
    def setUp(self):
        self.client=TestClient(server.app)
        self.headers={"Authorization":"Bearer "+server.TOKEN}
    def post(self,path,p):
        return self.client.post("/api/v1/"+path,json=p,headers=self.headers)
    def test_health_and_web(self):
        self.assertTrue(self.client.get("/api/v1/health").json()["engine_exists"])
        self.assertEqual(self.client.get("/").status_code,200)
        self.assertEqual(self.client.get("/logo.png").status_code,200)
        self.assertEqual(self.client.get("/api/v1/options").status_code,401)
    def test_options_all(self):
        r=self.client.get("/api/v1/options",headers=self.headers)
        self.assertEqual(r.status_code,200,r.text)
        opts=r.json()["options"]
        self.assertTrue(any(o["name"]=="MultiPV" for o in opts))
        # One real short analysis per option, including each combo choice.
        for o in opts:
            n=o["name"]
            if o["managed"]: continue
            vals=([False,True] if o["type"]=="check" else
                  o["choices"] if o["type"]=="combo" else
                  [o["min"],min(o["max"],128) if n=="Hash" else o["max"]] if o["type"]=="spin" else
                  [o["default"]])
            for v in vals:
                with self.subTest(option=n,value=v):
                    r=self.post("test-options",{"depth":2,"options":{n:v}})
                    self.assertEqual(r.status_code,200,r.text)
                    self.assertTrue(r.json()["result"]["bestmove"])
    def test_validation(self):
        self.assertEqual(self.post("validate-fen",{}).json()["legal_moves"].__len__(),20)
        self.assertEqual(self.post("validate-fen",{"fen":"invalid"}).status_code,422)
        self.assertEqual(self.post("validate-fen",{"moves":["e2e5"]}).status_code,422)
        for options in [{"Hash":129},{"Hash":True},{"Material":401},{"Poda Lance Nulo":"bad"},{"BookFile":"../x.bin"},{"unknown":1}]:
            self.assertEqual(self.post("analyze",{"depth":2,"options":options}).status_code,422)
    def test_analyze(self):
        r=self.post("analyze",{"depth":4,"moves":["e2e4","e7e5"]})
        self.assertEqual(r.status_code,200,r.text)
        d=r.json()
        import chess
        b=chess.Board(d["fen"])
        self.assertIn(chess.Move.from_uci(d["bestmove"]),b.legal_moves)
        self.assertIsNotNone(d["score"]["white_cp"])
    def test_arena_levels(self):
        cases = [{"mode":"depth","depth":3},{"mode":"time_per_move","time_ms":500},{"mode":"nodes","nodes":1000},{"mode":"mate","mate":1},{"mode":"blitz","white_time_ms":5000,"black_time_ms":5000,"white_increment_ms":100,"black_increment_ms":100,"moves_to_go":20}]
        for level in cases:
            with self.subTest(level=level):
                r=self.post("analyze",{"level":level,"options":{"OwnBook":False}})
                self.assertEqual(r.status_code,200,r.text)
                self.assertTrue(r.json().get("bestmove") or r.json().get("game_over"))
        r=self.post("analyze",{"level":{"mode":"infinite"}})
        self.assertEqual(r.status_code,422)

    def test_multipv(self):
        r=self.post("analyze",{"depth":2,"multipv":3})
        self.assertEqual(r.status_code,200,r.text)
        self.assertEqual(len(r.json()["variations"]),3)
    def test_terminal(self):
        r=self.post("analyze",{"moves":["f2f3","e7e5","g2g4","d8h4"]})
        self.assertEqual(r.status_code,200,r.text)
        self.assertTrue(r.json()["game_over"])

if __name__=="__main__":
    unittest.main(verbosity=2)
