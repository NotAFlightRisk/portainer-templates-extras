import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from build import REPO_URL, build, env_default

TEMPLATE = {
    "title": "Thing",
    "name": "thing",
    "description": "Does a thing. Source: https://github.com/you/thing",
    "categories": ["Tools"],
    "platform": "linux",
    "logo": "https://example.com/logo.png",
    "restart_policy": "unless-stopped",
    "env": [{"name": "THING_PORT", "label": "Port", "default": "8080"}],
    "note": "Open port 8080",
}

COMPOSE = """services:
  app:
    image: you/thing:1
    restart: unless-stopped
    ports:
      - "${THING_PORT:-8080}:8080"
"""


def with_env(*env):
    """The template and compose file with these fields added, matching defaults and all"""
    values = "".join(
        f"      {v['name']}: ${{{v['name']}:-{env_default(v)}}}\n" for v in env
    )
    template = TEMPLATE | {"env": [*TEMPLATE["env"], *env]}
    return template, f"{COMPOSE}    environment:\n{values}"


class BuildTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.apps = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def add(self, slug, template, compose=COMPOSE):
        folder = self.apps / slug
        folder.mkdir()
        text = template if isinstance(template, str) else json.dumps(template)
        (folder / "template.json").write_text(text)
        (folder / "compose.yml").write_text(compose)

    def problems(self):
        return [message for _, message in build(self.apps)[1]]

    def test_app_builds_clean_and_points_portainer_at_its_compose_file(self):
        self.add("thing", TEMPLATE)
        output, problems = build(self.apps)
        self.assertEqual(problems, [])
        self.assertEqual(output["version"], "3")
        repository = {"url": REPO_URL, "stackfile": "apps/thing/compose.yml"}
        self.assertEqual(
            output["templates"][0],
            {"id": 1, "type": 3, **TEMPLATE, "repository": repository},
        )

    def test_app_without_a_compose_file_is_caught(self):
        self.add("thing", TEMPLATE)
        (self.apps / "thing" / "compose.yml").unlink()
        self.assertEqual(
            build(self.apps)[1], [("apps/thing/compose.yml", "is missing")]
        )

    def test_ids_follow_title_order(self):
        self.add("zed", TEMPLATE | {"title": "Zed", "name": "zed"})
        self.add("able", TEMPLATE | {"title": "able", "name": "able"})
        titles = [(t["id"], t["title"]) for t in build(self.apps)[0]["templates"]]
        self.assertEqual(titles, [(1, "able"), (2, "Zed")])

    def test_number_where_portainer_wants_a_string_is_caught(self):
        self.add(
            "thing",
            TEMPLATE | {"env": [{"name": "PORT", "label": "Port", "default": 8080}]},
        )
        self.assertIn("$.env[0].default: 8080 is not of type 'string'", self.problems())

    def test_every_image_needs_a_tag(self):
        images = ["you/thing", "localhost:5000/thing", "you/thing@sha256:abc"]
        for index, image in enumerate(images):
            name = f"thing{index}"
            template = TEMPLATE | {"title": name, "name": name}
            self.add(name, template, COMPOSE.replace("you/thing:1", image))
        self.assertEqual(self.problems(), ["app needs an image with a tag"] * 3)

    def test_select_needs_exactly_one_default(self):
        options = [{"text": "A", "value": "a"}, {"text": "B", "value": "b"}]
        self.add(
            "thing", *with_env({"name": "MODE", "label": "Mode", "select": options})
        )
        self.assertEqual(
            self.problems(), ["env MODE needs exactly one select option marked default"]
        )

    def test_build_owned_keys_are_refused(self):
        self.add("thing", TEMPLATE | {"id": 7})
        self.assertEqual(self.problems(), ["leave id out, the build fills them in"])

    def test_container_template_keys_are_pointed_at_compose(self):
        self.add("thing", TEMPLATE | {"image": "you/thing:1", "ports": ["80:80/tcp"]})
        self.assertEqual(self.problems(), ["put image, ports in compose.yml instead"])

    def test_broken_json_is_reported_not_raised(self):
        self.add("thing", '{"title": ')
        self.assertEqual(len(self.problems()), 1)

    def test_titles_that_only_differ_by_case_and_punctuation_clash(self):
        self.add("thing", TEMPLATE)
        self.add("thing-two", TEMPLATE | {"title": "THING!", "name": "thing-two"})
        self.assertEqual(self.problems(), ["same title as apps/thing"])

    def test_env_and_compose_have_to_agree(self):
        compose = COMPOSE.replace("${THING_PORT:-8080}", "${THING_PORT:-9090}")
        compose += "    environment:\n      SECRET: ${THING_SECRET:?set it}\n"
        compose += "      TOKEN: $THING_TOKEN\n      EXTRA: ${THING_EXTRA:+on}\n"
        env = TEMPLATE["env"] + [{"name": "THING_UNUSED", "label": "Unused"}]
        self.add("thing", TEMPLATE | {"env": env}, compose)
        self.assertEqual(
            sorted(self.problems()),
            [
                "defaults THING_PORT to '9090' but the template says '8080'",
                "needs ${THING_SECRET} but the template has no env for it",
                "needs ${THING_TOKEN} but the template has no env for it",
                "never uses env THING_UNUSED",
            ],
        )

    def test_variables_portainer_always_sends_need_the_colon(self):
        compose = COMPOSE.replace("${THING_PORT:-8080}", "${THING_PORT-8080}")
        compose += "    environment:\n      SECRET: ${THING_SECRET?set it}\n"
        env = TEMPLATE["env"] + [{"name": "THING_SECRET", "label": "Secret"}]
        self.add("thing", TEMPLATE | {"env": env}, compose)
        self.assertEqual(
            sorted(self.problems()),
            [
                "Portainer sends THING_PORT even when it's blank, so use ${THING_PORT:-...}",
                "Portainer sends THING_SECRET even when it's blank, so use ${THING_SECRET:?...}",
            ],
        )

    def test_variable_only_in_a_comment_is_unused(self):
        env = TEMPLATE["env"] + [{"name": "THING_UNUSED", "label": "Unused"}]
        self.add("thing", TEMPLATE | {"env": env}, COMPOSE + "    # ${THING_UNUSED}\n")
        self.assertEqual(self.problems(), ["never uses env THING_UNUSED"])

    def test_compose_that_portainer_would_mangle_is_caught(self):
        compose = COMPOSE.replace("restart: unless-stopped", "container_name: thing")
        compose += "    volumes:\n      - ./data:/data\n"
        self.add("thing", TEMPLATE, compose)
        self.assertEqual(
            sorted(self.problems()),
            [
                "app binds a host path, use a named volume",
                "app needs restart: unless-stopped",
                "app sets container_name, so the stack could only run once",
            ],
        )

    def test_reaching_into_the_host_is_refused(self):
        compose = COMPOSE + "    privileged: true\n    network_mode: host\n"
        compose += "    volumes:\n      - /var/run/docker.sock:/var/run/docker.sock\n"
        self.add("thing", TEMPLATE, compose)
        self.assertEqual(
            sorted(self.problems()),
            [
                "app asks for host access (privileged, network_mode)",
                "app binds a host path, use a named volume",
            ],
        )

    def test_secrets_never_get_a_default(self):
        password = {"name": "DB_PASSWORD", "label": "Password", "default": "changeme"}
        self.add("thing", *with_env(password))
        self.assertEqual(
            self.problems(),
            ["env DB_PASSWORD looks like a secret, so it can't have a default"],
        )

    def test_select_defaults_and_pass_style_names_count_as_secrets(self):
        options = [
            {"text": "A", "value": "a", "default": True},
            {"text": "B", "value": "b"},
        ]
        env = [
            {"name": "APP_SECRET", "label": "Secret", "select": options},
            {"name": "UPLOAD_PASS", "label": "Password", "default": "x"},
            {"name": "ACCESS_AUTH_CODE", "label": "Code", "default": "x"},
        ]
        self.add("thing", *with_env(*env))
        self.assertEqual(
            sorted(self.problems()),
            [
                f"env {name} looks like a secret, so it can't have a default"
                for name in ("ACCESS_AUTH_CODE", "APP_SECRET", "UPLOAD_PASS")
            ],
        )

    def test_out_of_range_port_is_caught(self):
        env = [{"name": "THING_PORT", "label": "Port", "default": "99999"}]
        compose = COMPOSE.replace(":-8080", ":-99999")
        self.add("thing", TEMPLATE | {"env": env}, compose)
        self.assertEqual(
            self.problems(), ["app port ${THING_PORT:-99999}:8080 is out of range"]
        )

    def test_empty_service_is_reported_not_raised(self):
        self.add("thing", TEMPLATE, COMPOSE + "  worker:\n")
        self.assertIn("worker is empty", self.problems())


if __name__ == "__main__":
    unittest.main()
