"""Workouts are listed and counted with list_observations, never with get_observation_samples (AIP-842).

Health Summary read a patient's workouts with `get_observation_samples` instead of `list_observations` in about
one run in four, and reported far too few sessions. Nothing in either description said which tool lists workouts.
These tests pin the intent, not the wording:

- `list_observations` names `Type=Activity` for workouts and keeps one counting rule, `totalCount`;
- `get_observation_samples` rules out listing or counting events, and no longer tells the model to always
  cap samples, since a cap keeps one reading per marker and the chat prompts leave it unset for workout
  calories;
- the row schema declares the workout-group fields the v2 list returns (ObservationController applies
  WorkoutGroupService; ObservationDto.WorkoutGroupId, IsWorkoutGroupPrimary, WorkoutGroupSize).
"""

import json
import os
from pathlib import Path
import re
import unittest


def find_operation(spec, operation_id):
    for item in spec["paths"].values():
        for operation in item.values():
            if isinstance(operation, dict) and operation.get("operationId") == operation_id:
                return operation
    raise AssertionError(f"{operation_id} is not in the spec")


def words(text):
    """The text with every run of spaces and line breaks made one space, so a re-wrapped line still matches."""
    return " ".join(text.split())


def parameter(operation, name):
    return next(p for p in operation.get("parameters", []) if p.get("name") == name)


class WorkoutsAreCountedWithListObservationsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spec = json.loads(Path(os.environ["ARII_OPENAPI_BUNDLE"]).read_text())
        cls.listing = words(find_operation(cls.spec, "list_observations")["description"])
        cls.samples_op = find_operation(cls.spec, "get_observation_samples")
        cls.samples = words(cls.samples_op["description"])

    def test_list_observations_names_the_workout_type(self):
        self.assertRegex(self.listing, r"workouts?, use `Type=Activity`")
        self.assertIn("`DeviceTracking`", self.listing)

    def test_list_observations_keeps_one_counting_rule(self):
        self.assertIn("quote `totalCount`", self.listing)
        self.assertNotRegex(self.listing, r"(?i)count each group once")
        self.assertIn("`workoutGroupId`", self.listing)
        self.assertRegex(self.listing, r"(?i)do not add up the `totalCount`")

    def test_a_grouped_workout_only_may_be_counted_twice(self):
        # workoutGroupSize counts Activity and DeviceTracking rows together (arii-api WorkoutGrouping.Group), so
        # with Type=Activity the other copy may not be in totalCount.
        self.assertIn("the count may include the same session from several sources", self.listing)

    def test_copies_are_grouped_only_within_two_seconds(self):
        # arii-api WorkoutGrouping.Tolerance: starts and ends must both be within 2 seconds.
        self.assertIn("Rows whose start and end times match within 2 seconds share a `workoutGroupId` (`workoutGroupSize`", self.listing)
        field = words(self.spec["components"]["schemas"]["ObservationDto"]["properties"]["workoutGroupId"]["description"])
        self.assertIn("match within 2 seconds", field)

    def test_ungrouped_copies_are_warned_about_too(self):
        # A copy further apart gets its own group of size 1, so workoutGroupSize alone never triggers the warning.
        self.assertRegex(self.listing, r"Copies further apart are not grouped, and each has size 1\.")
        self.assertRegex(self.listing, r"above 1, or workout rows from different sources overlap in time, say the count may include the same session")

    def test_an_activity_count_does_not_hide_device_tracking_workouts(self):
        # Only then: a caveat on every count would warn patients whose workouts are all Activity.
        self.assertRegex(self.listing, r"Only when it is 0, or the user asks for a complete list, also read `Type=DeviceTracking`")
        # Dexcom days and Whoop body measurements are DeviceTracking rows too, so totalCount is no workout count there.
        self.assertRegex(self.listing, r"There `totalCount` is not a workout count")
        self.assertRegex(self.listing, r"count only the rows with a `workoutGroupId`, and if `hasNextPage` is true, say there may be more")

    def test_samples_rule_out_listing_or_counting_events(self):
        self.assertRegex(self.samples, r"(?i)never use this to list or count (workouts or other )?events")

    def test_samples_no_longer_always_cap(self):
        texts = [self.samples, words(parameter(self.samples_op, "maxSamplesPerMarker")["description"])]
        for text in texts:
            with self.subTest(text=text[:60]):
                self.assertIsNone(re.search(r"(?i)always set", text))
        self.assertRegex(self.samples, r"leave it unset when you need one reading per event, such as each workout's calories")

    def test_the_row_schema_declares_the_workout_group_fields(self):
        row = self.spec["components"]["schemas"]["ObservationDto"]["properties"]
        expected = {"workoutGroupId": "string", "isWorkoutGroupPrimary": "boolean", "workoutGroupSize": "integer"}
        for field, kind in expected.items():
            with self.subTest(field=field):
                self.assertIn(field, row)
                self.assertEqual(row[field].get("type"), kind)
                self.assertIs(row[field].get("nullable"), True)


if __name__ == "__main__":
    unittest.main()
