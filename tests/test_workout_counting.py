"""Workouts are listed and counted with list_observations, never with get_observation_samples (AIP-842).

Health Summary read a patient's workouts with `get_observation_samples` instead of `list_observations` in about
one run in four, and reported far too few sessions. Nothing in either description said which tool lists workouts.
These tests pin the intent, not the wording:

- `list_observations` reads `Type=Activity` and `Type=DeviceTracking` for workouts and counts each `workoutGroupId`
  once; every other count is `totalCount`;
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
        self.assertIn("To list or count workouts, read `Type=Activity` and `Type=DeviceTracking`, one call each", self.listing)

    def test_list_observations_keeps_one_counting_rule(self):
        self.assertIn("quote `totalCount`", self.listing)
        self.assertNotRegex(self.listing, r"(?i)count each group once")
        self.assertIn("`workoutGroupId`", self.listing)
        self.assertRegex(self.listing, r"(?i)do not add up the `totalCount`")

    def test_copies_that_are_not_grouped_may_be_counted_twice(self):
        self.assertIn("the count may include the same session from several sources", self.listing)

    def test_copies_are_grouped_only_within_two_seconds(self):
        # arii-api WorkoutGrouping.Tolerance: starts and ends must both be within 2 seconds.
        self.assertIn("Rows whose start and end times match within 2 seconds share a `workoutGroupId` (`workoutGroupSize`", self.listing)
        field = words(self.spec["components"]["schemas"]["ObservationDto"]["properties"]["workoutGroupId"]["description"])
        self.assertIn("match within 2 seconds", field)

    def test_ungrouped_copies_are_warned_about_too(self):
        # A copy further apart gets its own group, so counting groups counts it again.
        self.assertRegex(self.listing, r"Copies further apart are not grouped, and each has size 1\.")
        self.assertRegex(self.listing, r"When workout rows from different sources overlap in time under different ids, say the count may include the same session")

    def test_a_workout_count_always_reads_both_types(self):
        # Reading DeviceTracking only after a zero hides a connected app's workout in a week that also has a logged one.
        self.assertIn("so for a workout count also read `Type=DeviceTracking` for the same dates with `PageSize=100`", self.listing)
        self.assertNotIn("Only when it is 0", self.listing)
        # Dexcom days and Whoop body measurements are DeviceTracking rows too, so totalCount is no workout count there.
        self.assertIn("There `totalCount` is not a workout count", self.listing)
        self.assertIn("use only the rows with a `workoutGroupId`", self.listing)

    def test_a_workout_is_counted_once_across_both_types(self):
        self.assertIn("For workouts, do not quote `totalCount`: count each different `workoutGroupId` once across both types", self.listing)
        self.assertIn("Read every page of both types before you call a workout list or count complete", self.listing)

    def test_a_workouts_readings_are_matched_to_a_listed_workout(self):
        self.assertIn("keep only those whose `observationId` is one of the listed workouts", self.samples)
        self.assertIn("Never report a day's total or another device reading as a workout's calories", self.samples)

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
