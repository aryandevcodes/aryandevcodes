import shutil
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path
from xml.etree import ElementTree


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import update_profile


def sample_week(start, counts):
    from datetime import date as date_type, timedelta

    first = date_type.fromisoformat(start)
    return {
        "contributionDays": [
            {
                "date": (first + timedelta(days=index)).isoformat(),
                "contributionCount": count,
                "weekday": index,
            }
            for index, count in enumerate(counts)
        ]
    }


def sample_repo(name, stars, pushed, language):
    return {
        "name": name,
        "stargazerCount": stars,
        "pushedAt": pushed,
        "languages": {
            "edges": [{"size": 100, "node": {"name": language}}],
        },
    }


class ProfileUpdateTests(unittest.TestCase):
    def test_calendar_values_and_svg_generation_use_live_days(self):
        calendar = {
            "totalContributions": 8,
            "weeks": [
                sample_week("2026-01-04", [0, 2, 0, 0, 0, 0, 0]),
                sample_week("2026-01-11", [0, 6, 0, 0, 0, 0, 0]),
            ],
        }

        total, active, date_range, cells, weekly, months = update_profile.contribution_data(calendar)

        self.assertEqual((total, active), (8, 2))
        self.assertEqual(date_range, "04 JAN 2026 – 17 JAN 2026")
        self.assertEqual(len(cells), 2)
        self.assertEqual(weekly, [2, 6])
        self.assertIn(">JAN</text>", months[0])
        markup = update_profile.radar_markup(weekly)
        self.assertIn("weekly-high", markup)
        self.assertNotIn("<animate", markup)

    def test_calendar_keeps_all_54_possible_week_columns_inside_the_panel(self):
        from datetime import timedelta

        start = date(2025, 1, 5)
        weeks = [
            sample_week((start + timedelta(days=index * 7)).isoformat(), [1, 0, 0, 0, 0, 0, 0])
            for index in range(54)
        ]
        _, active, _, cells, weekly, _ = update_profile.contribution_data({
            "totalContributions": 54,
            "weeks": weeks,
        })

        self.assertEqual(active, 54)
        self.assertEqual(len(weekly), 54)
        self.assertEqual(len(cells), 54)
        self.assertIn('x="520.00"', cells[-1])


    def test_update_refuses_partial_repository_connection(self):
        with self.assertRaisesRegex(ValueError, "refusing to publish incomplete"):
            update_profile.update_assets(
                {"public_repos": 101},
                {"repositories": {"totalCount": 101, "nodes": []}},
                b"",
                "image/png",
                date(2026, 1, 18),
            )

    def test_update_refreshes_svg_text_calendar_and_avatar_without_invalid_xml(self):
        names = (
            "hero.svg", "about.svg", "connect.svg", "stack.svg", "closing.svg",
            "activity.svg", "project-double-ledger.svg", "project-syncora.svg", "project-civiguard.svg", "workzen.svg",
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_root = Path(temp_dir)
            for name in names:
                shutil.copy(ROOT / name, temp_root / name)

            repos = [
                sample_repo("double-ledger-banking-system", 5, "2026-11-11T00:00:00Z", "Java"),
                sample_repo("syncora", 2, "2026-04-09T00:00:00Z", "TypeScript"),
                sample_repo("civiguard", 2, "2026-04-10T00:00:00Z", "TypeScript"),
                sample_repo("workzen-hr-management-system", 1, "2025-11-10T00:00:00Z", "Java"),
            ]
            user = {
                "login": "aryandevcodes",
                "name": "Aryan & Raj",
                "followers": {"totalCount": 9},
                "repositories": {"totalCount": len(repos), "nodes": repos},
                "contributionsCollection": {
                    "contributionCalendar": {
                        "totalContributions": 8,
                        "weeks": [
                            sample_week("2026-01-04", [0, 2, 0, 0, 0, 0, 0]),
                            sample_week("2026-01-11", [0, 6, 0, 0, 0, 0, 0]),
                        ],
                    }
                },
            }

            old_root = update_profile.ROOT
            update_profile.ROOT = temp_root
            try:
                update_profile.update_assets(
                    {"public_repos": 21},
                    user,
                    b"test-avatar",
                    "image/png",
                    date(2026, 1, 18),
                )
            finally:
                update_profile.ROOT = old_root

            for name in names:
                ElementTree.parse(temp_root / name)
            self.assertIn("Aryan &amp; Raj", (temp_root / "hero.svg").read_text())
            self.assertIn("21 REPOS / 9 FOLLOWERS", (temp_root / "about.svg").read_text())
            self.assertIn("LANGUAGES / JAVA / TYPESCRIPT", (temp_root / "stack.svg").read_text())
            activity = (temp_root / "activity.svg").read_text()
            self.assertIn('id="github-contributions"', activity)
            self.assertIn(">8</text>", activity)
            self.assertIn("2 contributions on 2026-01-05", activity)
            self.assertIn("GITHUB-DATA:CALENDAR:START", activity)
            self.assertIn("data:image/png;base64,", (temp_root / "connect.svg").read_text())
            self.assertIn("WORKZEN / 1 STAR", (temp_root / "workzen.svg").read_text())
            self.assertIn("★ 5 / PUSHED 2026-11-11", (temp_root / "project-double-ledger.svg").read_text())
            self.assertIn("★ 2 / PUSHED 2026-04-09", (temp_root / "project-syncora.svg").read_text())


if __name__ == "__main__":
    unittest.main()
