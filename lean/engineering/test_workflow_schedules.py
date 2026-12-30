"""Exercise the event boundary of the generated topic tree."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import yaml

from paper_workflows import WORKFLOWS, WorkflowLoader


def load_workflows(directory):
    """Read the workflow files GitHub can load, rejecting scheduled runs."""
    workflows = {}
    errors = []
    for path in sorted(directory.iterdir()):
        if path.name.endswith((".yml.template-new", ".yaml.template-new")):
            errors.append(f"{path.name}: unresolved template update")
        if path.suffix not in (".yml", ".yaml"):
            continue
        try:
            workflow = yaml.load(path.read_bytes(), Loader=WorkflowLoader)
            events = workflow["on"]
            if isinstance(events, str):
                events = [events]
            if not isinstance(events, (list, dict)) or not events or any(
                not isinstance(event, str) or not event for event in events
            ):
                raise ValueError("expected a nonempty Actions on declaration")
            if "<<" in workflow or "<<" in events:
                raise ValueError("unsupported workflow or event merge key")
            if "schedule" in events:
                raise ValueError("on.schedule would create scheduled runs in generated topics")
            workflows[path.name] = workflow
        except (KeyError, TypeError, ValueError, yaml.YAMLError) as error:
            errors.append(f"{path.name}: {error}")
    if errors:
        raise ValueError("\n".join(errors))
    return workflows


class WorkflowSchedules(unittest.TestCase):
    def test_template_has_no_scheduled_workflows(self):
        workflows = load_workflows(WORKFLOWS)
        self.assertIn("paper-proof.yml", workflows)
        self.assertIn("paper-publish.yml", workflows)

    def test_schedule_in_all_event_forms_is_rejected(self):
        for event in ("schedule", "[push, schedule]", '{ "schedule": [{cron: "34 * * * *"}] }'):
            with self.subTest(event=event), TemporaryDirectory() as directory:
                root = Path(directory)
                (root / "mutated.yaml").write_text(f"on: {event}\n", encoding="utf-8")
                with self.assertRaisesRegex(ValueError, r"mutated\.yaml: on\.schedule"):
                    load_workflows(root)

    def test_ordinary_events_and_mentions_of_schedule_are_accepted(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "push.yml").write_text("on: push # schedule\n", encoding="utf-8")
            (root / "recovery.yaml").write_text(
                '"on": [push, workflow_dispatch]\njobs: {schedule: {}}\n', encoding="utf-8"
            )
            self.assertEqual(set(load_workflows(root)), {"push.yml", "recovery.yaml"})

    def test_unresolved_sync_and_ambiguous_trigger_are_rejected(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "pages.yml.template-new").touch()
            (root / "duplicate.yml").write_text("on: push\non: schedule\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, r"(?s)duplicate\.yml: Duplicate.*pages\.yml\.template-new: unresolved"):
                load_workflows(root)

    def test_missing_and_malformed_events_are_rejected(self):
        for text in ("name: missing\n", "on:\n", "on: [push, {schedule: []}]\n"):
            with self.subTest(text=text), TemporaryDirectory() as directory:
                root = Path(directory)
                (root / "invalid.yml").write_text(text, encoding="utf-8")
                with self.assertRaisesRegex(ValueError, r"invalid\.yml:"):
                    load_workflows(root)


if __name__ == "__main__":
    unittest.main()
