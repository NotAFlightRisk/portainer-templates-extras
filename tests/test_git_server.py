import subprocess
import sys
import tempfile
import unittest
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from build import git_servers, write
from git_server import commit
from try_on import Site


class GitServerTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.site, self.repo, self.clone = (Path(temp.name) / n for n in "abc")

    def serve(self):
        handler = partial(Site, directory=self.site, repo=self.repo)
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        Thread(target=server.serve_forever, daemon=True).start()
        return f"http://127.0.0.1:{server.server_port}/runtipi.git"

    @mock.patch.object(Site, "log_message")
    def test_git_can_clone_from_a_file_and_one_download(self, _):
        write({"apps/thing/config.json": "hello"}, self.repo)
        write(git_servers(commit(self.repo)), self.site)
        command = ["git", "clone", "-q", "--depth=1", self.serve(), self.clone]
        subprocess.run(command, check=True)
        cloned = self.clone / "apps" / "thing" / "config.json"
        self.assertEqual(cloned.read_text(), "hello")


if __name__ == "__main__":
    unittest.main()
