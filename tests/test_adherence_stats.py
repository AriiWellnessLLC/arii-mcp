"""Check the stats tool against the aggregate and per-prescription API responses."""

import json
import os
from pathlib import Path
import unittest


class AdherenceStatsContractTest(unittest.TestCase):
    def test_optional_prescription_breakdown_keeps_totals_and_window_filters(self):
        spec = json.loads(Path(os.environ["ARII_OPENAPI_BUNDLE"]).read_text())
        op = spec["paths"]["/api/v1/user-products/user/{userId}/adherence-stats"]["get"]
        self.assertEqual(op["operationId"], "get_adherence_stats")
        query = {p["name"]: p for p in op["parameters"] if p.get("in") == "query"}
        self.assertIn("breakdownBy", query)
        self.assertEqual(query["breakdownBy"]["schema"], {"type": "string", "enum": ["prescription"]})
        categories = ["Medication", "Supplement"]
        self.assertEqual(query["type"]["schema"]["enum"], categories)
        for name in ("startDate", "endDate"):
            self.assertEqual(query[name]["schema"], {"type": "string", "format": "date"})
        for name in ("type", "startDate", "endDate", "breakdownBy"):
            self.assertFalse(query[name].get("required", False))
            self.assertNotIn("default", query[name]["schema"])

        schemas = spec["components"]["schemas"]
        response = op["responses"]["200"]["content"]["application/json"]["schema"]
        self.assertEqual(response["$ref"], "#/components/schemas/AdherenceStatsResponse")
        stats = schemas["AdherenceStatsResponse"]
        totals = {"total", "taken", "skipped", "missed", "pending", "adherenceRate"}
        self.assertEqual(set(stats["required"]), totals)
        self.assertEqual(
            stats["properties"]["breakdown"]["$ref"], "#/components/schemas/PrescriptionAdherenceBreakdown"
        )
        breakdown = schemas["PrescriptionAdherenceBreakdown"]["properties"]
        self.assertEqual(breakdown["by"]["enum"], ["prescription"])
        self.assertEqual(breakdown["items"]["type"], "array")
        self.assertEqual(
            breakdown["items"]["items"]["$ref"], "#/components/schemas/PrescriptionAdherenceStats"
        )
        row = schemas["PrescriptionAdherenceStats"]["properties"]
        self.assertEqual(set(row), totals | {"productLineageId", "displayName", "productType"})
        self.assertEqual(row["productLineageId"]["format"], "uuid")
        self.assertEqual(row["displayName"]["type"], "string")
        self.assertEqual(row["productType"]["enum"], categories)
        for field in totals:
            expected = "number" if field == "adherenceRate" else "integer"
            self.assertEqual(stats["properties"][field]["type"], expected)
            self.assertEqual(row[field]["type"], expected)
