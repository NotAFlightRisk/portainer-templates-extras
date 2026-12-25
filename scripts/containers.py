"""Asks Docker how an app's containers are doing, who runs them, and what they can write to"""

import json
import subprocess
from datetime import UTC, datetime, timedelta
from pathlib import Path

STEADY = timedelta(seconds=15)


def docker(*args, **kwargs):
    return subprocess.run(
        ["docker", *args], check=True, text=True, capture_output=True, **kwargs
    )


def in_busybox(source, command):
    """Runs something as root in a volume or a folder, making it first if it isn't there"""
    # With -w instead of cd, Docker hands an empty volume over to root
    shell = ["busybox", "sh", "-c", f"cd /it && {command}"]
    return docker("run", "--rm", "-v", f"{source}:/it", *shell).stdout


def containers(name):
    """What Docker knows about each of an app's containers, even the ones that have stopped"""
    project = f"label=com.docker.compose.project={name}"
    ids = docker("ps", "-aq", "--filter", project).stdout.split()
    return json.loads(docker("inspect", *ids).stdout)


def trouble(state):
    """What's up with a container that isn't healthy, or hasn't stayed up for long yet"""
    if state["Status"] != "running":
        return state["Status"]
    health = state.get("Health") or {"Status": "healthy"}
    if health["Status"] == "starting":
        return "still waiting on its healthcheck"
    if health["Status"] == "unhealthy":
        return f"unhealthy, with {health['Log'][-1]['Output'].strip()!r}"
    up = datetime.now(UTC) - datetime.fromisoformat(state["StartedAt"])
    return None if up >= STEADY else "restarting"


def access(source):
    """(uid, gid, mode) of a volume or a folder"""
    uid, gid, mode = in_busybox(source, "stat -c '%u %g %a' .").split()
    return int(uid), int(gid), int(mode, 8)


def can_write(user, place):
    (uid, gid), (owner, group, mode) = user, place
    bit = 0o200 if uid == owner else 0o020 if gid == group else 0o002
    return uid == 0 or bool(mode & bit)


def users(container):
    """(uid, gid) for everything that's running in a container"""
    lines = docker("top", container, "-eo", "pid,uid,gid").stdout.splitlines()[1:]
    return {tuple(map(int, line.split()[1:])) for line in lines}


def locked_out(name, volumes):
    """{volume: uid:gid} for anyone who could write to it, until it was a folder"""
    return {
        volume: f"{user[0]}:{user[1]}"
        for container in containers(name)
        for mount in container["Mounts"]
        if (volume := Path(mount["Source"]).name) in volumes
        for user in users(container["Id"])
        if can_write(user, volumes[volume])
        and not can_write(user, access(mount["Source"]))
    }
