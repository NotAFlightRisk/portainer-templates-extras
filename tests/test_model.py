import unittest

from helpers import COMPOSE, DETAILS, AppsTest, with_env, with_settings


class LoadTest(AppsTest):
    def test_defaults_and_whats_required_come_from_compose(self):
        details = with_settings(THING_KEY={"label": "Key"}, THING_TZ={"label": "Zone"})
        compose = with_env("KEY: ${THING_KEY:?set it}", "TZ: ${THING_TZ:-UTC}")
        app = self.load(details, compose)
        found = [(s.name, s.default, s.required) for s in app.settings]
        self.assertEqual(
            found,
            [
                ("THING_PORT", "8080", False),
                ("THING_KEY", "", True),
                ("THING_TZ", "UTC", False),
            ],
        )

    def test_images_have_their_tag_defaults_filled_in(self):
        details = with_settings(THING_TAG={"label": "Tag", "advanced": True})
        app = self.load(details, COMPOSE.replace("thing:1", "thing:${THING_TAG:-2}"))
        self.assertEqual(app.images, ["you/thing:2"])

    def test_a_wrapped_note_reads_back_as_whole_paragraphs(self):
        app = self.load(DETAILS | {"note": "One\nline.\n\nAnother.\n"})
        self.assertEqual(app.paragraphs, ["One line.", "Another."])

    def test_a_setting_only_one_file_knows_about_is_caught(self):
        self.add(
            with_settings(THING_OLD={"label": "Old"}), with_env("A: ${THING_NEW:-}")
        )
        self.assertEqual(
            self.problems(),
            [
                "settings has THING_OLD, but compose.yml never uses it",
                "settings needs THING_NEW, as compose.yml uses it",
            ],
        )

    def test_a_variable_in_a_comment_doesnt_count(self):
        self.add(with_settings(OLD={"label": "Old"}), COMPOSE + "    # ${OLD}\n")
        self.assertEqual(
            self.problems(), ["settings has OLD, but compose.yml never uses it"]
        )

    def test_a_variable_passed_straight_through_counts(self):
        self.add(DETAILS, with_env("JWT_SECRET:"))
        self.assertEqual(
            self.problems(), ["settings needs JWT_SECRET, as compose.yml uses it"]
        )

    def test_unknown_keys_and_wrong_types_are_refused(self):
        self.add(DETAILS | {"title": "Thing", "name": 7})
        self.assertEqual(
            sorted(self.problems()),
            [
                "$.name: 7 is not of type 'string'",
                "$: Additional properties are not allowed ('title' was unexpected)",
            ],
        )

    def test_missing_and_broken_files_are_reported_not_raised(self):
        self.add("name: [", slug="broken")
        self.add("", slug="empty")
        self.add(slug="missing")
        (self.folder / "missing" / "compose.yml").unlink()
        broken, empty, missing = self.problems()
        self.assertIn("is not valid YAML", broken)
        self.assertEqual(empty, "should be a list of keys and values")
        self.assertEqual(missing, "is missing")

    def test_compose_files_with_nothing_to_run_are_caught(self):
        self.add(compose="services: {}", slug="none")
        self.add(compose=COMPOSE + "  worker:\n", slug="worker")
        self.assertEqual(self.problems(), ["no services", "worker is empty"])

    def test_lists_and_maps_the_wrong_way_round_are_caught(self):
        self.add(compose=with_env("- A=b") + "    volumes: a\n")
        self.assertEqual(
            self.problems(),
            [
                "app needs its environment as NAME: value",
                "app needs its volumes as a list",
            ],
        )


class YamlTest(AppsTest):
    def options(self, options):
        setting = f"{{label: Mode, options: {options}}}"
        details = (
            "{name: Thing, description: A thing., categories: [Tools], note: Hi,"
            " source: 'https://example.com', logo: 'https://example.com/a.png',"
            f" settings: {{THING_PORT: {{label: Port}}, MODE: {setting}}}}}"
        )
        self.add(details, with_env("MODE: ${MODE:-false}"))

    def test_yes_and_no_stay_words(self):
        self.options("{false: No, true: Yes}")
        app = self.load(
            (self.folder / "thing" / "app.yml").read_text(),
            with_env("MODE: ${MODE:-false}"),
        )
        self.assertEqual(app.settings[1].options, {"false": "No", "true": "Yes"})

    def test_listing_something_twice_is_caught(self):
        self.options("{false: No, false: Yes}")
        self.assertIn("false is listed twice", self.problems()[0])


if __name__ == "__main__":
    unittest.main()
