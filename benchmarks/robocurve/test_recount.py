"""Reject changes to the pinned release projection or source shape."""
import json
import unittest

import recount


class Integrity(unittest.TestCase):
    def test_round_trip(self):
        data = recount.check(recount.SNAPSHOT)
        self.assertEqual(recount.summarize(data),data["summary"])

    def test_edits(self):
        def bottle(db):
            return db["batches"]["set-63"]["tasks"]["Bottle"]
        for mutation in (
            lambda db: db.update(selected_rows_sha256="0"*64),
            lambda db: bottle(db).update(score_counts={"0":18,"100":1,"90":1}),
            lambda db: bottle(db).update(score_counts={"0":17,"100":2}),
            lambda db: bottle(db)["examples"][0].update(trial=2),
            lambda db: bottle(db)["examples"][0].update(video="https://example.org/test.mp4"),
            lambda db: bottle(db)["examples"][0].update(log="https://runs.robocurve.org/../test.html"),
            lambda db: bottle(db)["examples"][0].update(human_label=False),
            lambda db: db["batches"]["codex"].update(control="end-effector"),
            lambda db: db["batches"]["claude-code"].update(mode="standard"),
            lambda db: bottle(db)["examples"][9].update(points=0)
        ):
            data = recount.check(recount.SNAPSHOT)
            mutation(data)
            with self.assertRaises(ValueError):
                recount.summarize(data)

    def test_parser(self):
        d = {"fields":["trial","test"],"columns":[{"values":[1,2]},{"indices":[0,1],"dictionary":["a","b"]}],
             "count":2,"origins":["https://runs.robocurve.org"]}
        def table():
            return '<script type="application/json" id="runs-data">'+json.dumps(d)+'</script>'
        self.assertEqual(recount.decode(table())[1],[{"trial":1,"test":"a"},{"trial":2,"test":"b"}])
        for invalid in ("",table()+table(),table().replace("application/json","text/javascript")):
            with self.assertRaises(ValueError):
                recount.decode(invalid)
        d["columns"][1]["indices"][0] = -1
        with self.assertRaises(ValueError):
            recount.decode(table())

if __name__ == "__main__":
    unittest.main()
