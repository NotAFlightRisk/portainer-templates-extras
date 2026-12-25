import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from helpers import COMPOSE, DB, DETAILS, AppsTest, with_env
from hostnames import pointed_at, renamed

PASSWORD = "${PASSWORD:?Set a user/password}"


class HostnamesTest(AppsTest):
    def moved(self, name, value):
        service = {"environment": {name: value}}
        return pointed_at(service, {"db": "other", "db-2": "more"})["environment"][name]

    def test_it_finds_every_way_that_an_app_can_point_at_another(self):
        for name, value, expected in [
            ("DB_HOST", "db", "other"),
            ("postgres__host", "db-2", "more"),
            ("DB_HOST", "db:5432", "other:5432"),
            ("BACKEND", "db", "other"),
            ("BACKEND", "db:80", "other:80"),
            ("NODES", "db:80,db-2:81", "other:80,more:81"),
            ("CACHE", "http://db", "http://other"),
            ("URL", "r2dbc:postgresql://db/db", "r2dbc:postgresql://other/db"),
            ("URL", "postgres://db@db:5432/db", "postgres://db@other:5432/db"),
            (
                "URL",
                f"postgres://db:{PASSWORD}@db:5432/db",
                f"postgres://db:{PASSWORD}@other:5432/db",
            ),
            (
                "SOURCE",
                f"user=db password={PASSWORD} host=db port=1 dbname=db",
                f"user=db password={PASSWORD} host=other port=1 dbname=db",
            ),
            ("SOURCE", "Host=db-2;Database=db", "Host=more;Database=db"),
        ]:
            with self.subTest(value=value):
                self.assertEqual(self.moved(name, value), expected)

    def test_it_leaves_anything_that_only_looks_like_one(self):
        for name, value in [
            ("DB_TYPE", "db"),
            ("DB_NAME", "db"),
            ("URL", "http://db.example.com/db"),
            ("URL", "https://example.com/db:latest"),
            ("FOLDER", "/data/db"),
            ("HINT", "${KEY:?Get one from your db}"),
        ]:
            with self.subTest(value=value):
                self.assertEqual(self.moved(name, value), value)

    def test_commands_change_too_but_the_services_keep_their_names(self):
        compose = COMPOSE + "    command: [wait, 'http://db:80']\n" + DB
        app = renamed(self.load(DETAILS, compose), lambda name: f"x_{name}")
        self.assertEqual([*app.services], ["app", "db"])
        self.assertEqual(app.services["app"]["command"], ["wait", "http://x_db:80"])

    def test_a_worker_that_shares_a_volume_doesnt_have_to_look_for_the_app(self):
        volume = "    volumes: [thing-data:/data]\n"
        waits = COMPOSE + volume + "    depends_on: [db]\n" + DB
        self.add(compose=waits + volume + "volumes:\n  thing-data:\n")
        self.assertEqual(self.problems(), [])

    def test_it_asks_rather_than_guesses(self):
        self.add(compose=with_env("QUEUE: db") + DB)
        [problem] = self.problems()
        self.assertIn("QUEUE: db, which could be a hostname", problem)


if __name__ == "__main__":
    unittest.main()
