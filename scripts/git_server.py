"""Answers git's first question, so the site only has to pass the download itself on to GitHub"""

import os
import subprocess

TYPE = "application/x-git-upload-pack-"
CAN = (
    "multi_ack thin-pack side-band side-band-64k ofs-delta shallow no-progress include-tag"
    " multi_ack_detailed no-done symref=HEAD:refs/heads/main object-format=sha1"
)


def packet(line):
    """A line with its length in front, which is how git sends them"""
    return f"{len(line) + 4:04x}{line}"


def refs(commit):
    """A repo with nothing in it but a main branch, for /info/refs"""
    lines = [f"{commit} HEAD\0{CAN}\n", f"{commit} refs/heads/main\n"]
    service = packet("# service=git-upload-pack\n")
    return f"{service}0000{''.join(map(packet, lines))}0000"


def commit(folder):
    """Turns a folder into a repo with one commit in it, for trying all of this out"""
    who = {"NAME": "Smoke", "EMAIL": "smoke@example.com"}
    names = {f"GIT_{role}_{k}": who[k] for role in ("AUTHOR", "COMMITTER") for k in who}

    def git(*args):
        done = subprocess.run(
            ["git", "-C", folder, *args],
            env=os.environ | names,
            capture_output=True,
            text=True,
            check=True,
        )
        return done.stdout.strip()

    git("init", "-q", "-b", "main")
    git("add", "--all")
    made = git("commit-tree", git("write-tree"), "-m", "Everything")
    git("update-ref", "refs/heads/main", made)
    return made
