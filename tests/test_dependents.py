"""Check get_dependents (AIP-820) in a Redocly JSON bundle of arii.yaml against arii-api's
DependentProfileController: GET api/v2/DependentProfile/all takes the caller from the session and returns
DependentProfileDto rows, whose dependentUserId (not id) is the user id every read takes."""

import json
import os
from pathlib import Path
import unittest


class DependentsContractTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = cls.spec = json.loads(Path(os.environ["ARII_OPENAPI_BUNDLE"]).read_text())
        cls.op = spec["paths"]["/api/v2/DependentProfile/all"]["get"]
        cls.schema = spec["components"]["schemas"]["DependentProfileDto"]
        cls.text = " ".join(cls.op["description"].split())

    def test_tool_name_and_read_only_hints(self):
        self.assertEqual(self.op["operationId"], "get_dependents")
        self.assertTrue(self.op["x-mcp-annotations"]["readOnlyHint"])
        self.assertTrue(self.op["x-mcp-annotations"]["idempotentHint"])

    def test_takes_no_user_id(self):
        # The controller reads the caller from the session; a userId parameter would invite the agent to send
        # the selected profile's id and believe it narrowed something.
        self.assertNotIn("parameters", self.op)

    def test_returns_a_list_of_dependents(self):
        schema = self.op["responses"]["200"]["content"]["application/json"]["schema"]
        self.assertEqual(schema["type"], "array")
        self.assertEqual(schema["items"], {"$ref": "#/components/schemas/DependentProfileDto"})

    def test_names_dependent_user_id_as_the_read_id_and_warns_off_the_profile_id(self):
        props = self.schema["properties"]
        self.assertIn("`userId` to send", " ".join(props["dependentUserId"]["description"].split()))
        self.assertIn("never send it as `userId`", " ".join(props["id"]["description"].split()))
        self.assertIn("read their data with its `dependentUserId` as the `userId`", self.text)

    def test_says_never_answer_about_someone_else_from_the_callers_own_record(self):
        # AIP-820: the chat read the guardian's own record and presented it as the child's.
        self.assertIn("Never answer a question about someone else from the signed-in person's own record", self.text)

    def test_only_for_people_the_caller_looks_after_never_a_patients_family(self):
        # The list is keyed on the caller: on a provider's turn, "her daughter Mia" would match the provider's own
        # daughter and read the wrong person.
        self.assertIn("never a patient's family", self.text)

    def test_ambiguous_or_no_match_reads_nothing(self):
        self.assertIn("More than one could fit, or none: read nothing and ask which person", self.text)
        self.assertIn("Never pick a row just because it is the only one", self.text)

    def test_the_spec_wide_subject_rule_names_the_exception(self):
        # Without it the top-level "whose data comes from the execution context" rule wins and the guardian is read.
        info = " ".join(self.spec["info"]["description"].split())
        self.assertIn("reads that person's `dependentUserId` from `get_dependents`", info)
        self.assertIn('"Guardian asking about their child"', info)
        path = " ".join(self.spec["components"]["parameters"]["AriiUserIdPath"]["description"].split())
        self.assertIn("`dependentUserId` from `get_dependents`", path)

    def test_bearer_only_is_in_the_operation_description(self):
        # The gateway does not show response text to the model, so "Bearer" on the 401 response alone never
        # reaches the agent (Airia, 2026-11-23 for the marker reads, again 2026-12-08 for this tool).
        self.assertIn("Bearer only: under API Key it returns 401.", self.text)

    def test_sex_is_the_number_the_api_sends(self):
        # The API serialises the Sex enum without a string converter, so it arrives as 0, 1 or 2.
        self.assertEqual(self.schema["properties"]["sex"]["type"], "integer")


if __name__ == "__main__":
    unittest.main()
