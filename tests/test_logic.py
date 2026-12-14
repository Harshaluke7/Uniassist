"""Tests for the pure logic (no models needed). Run: python tests/test_logic.py"""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from PIL import Image

import config
import storage
from complaint_logic import ComplaintAnalyzer, build_letter, extract_location, fuse, priority_for
from vision_engine import label_to_issue

# label mapping
assert label_to_issue("overflow") == ("Cleanliness", "Overflowing bin")
assert label_to_issue("Water Leakage") == ("Water", "Water leakage")
assert label_to_issue("wall_crack") == ("Infrastructure", "Wall damage")
assert label_to_issue("electrical_hazard") == ("Electrical", "Electrical fault")
assert label_to_issue("monitor") == ("IT / ERP", "Lab equipment issue")
assert label_to_issue("garbage_bin") is None and label_to_issue("person") is None

# location and priority
assert extract_location("garbage near the library entrance") == "Library"
assert extract_location("problem in c block") == "C Block"
assert extract_location("nothing here") == "Not specified"
assert priority_for("Cleanliness", "Garbage", "garbage near library") == "Low"
assert priority_for("Electrical", "Electrical fault", "wire") == "High"
assert priority_for("Infrastructure", "Broken furniture", "sparks from the socket") == "High"

# fusion
agree = fuse(dict(category="Cleanliness", score=0.5), dict(category="Cleanliness", issue_type="Garbage", confidence=0.8))
assert agree["category"] == "Cleanliness" and not agree["needs_review"] and agree["confidence"] > 0.8
clash = fuse(dict(category="Water", score=0.45), dict(category="Cleanliness", issue_type="Garbage", confidence=0.9))
assert clash["needs_review"] and clash["category"] == "Cleanliness"
assert fuse(dict(category="Hostel", score=0.1), None)["category"] == "Other / General"
assert fuse(None, dict(category="Water", issue_type="Water leakage", confidence=0.7))["agreement"] == "Image only"


# analyzer with fake models
class FakeText:
    def classify(self, t):
        return dict(category="Cleanliness", score=0.5, ranking=[])


class FakeVision:
    def analyze(self, img):
        return dict(image=img, annotated=img, detections=[], notes=[],
                    issues=[dict(category="Cleanliness", issue_type="Garbage", confidence=0.9, label="garbage", source="YOLO")])


res = ComplaintAnalyzer(FakeText(), FakeVision()).analyze("Garbage near the library", Image.new("RGB", (50, 50)))
assert res["category"] == "Cleanliness" and res["location"] == "Library" and res["priority"] == "Low"
assert "Complaint regarding garbage" in build_letter(res)

# storage round trip in a temp folder
with tempfile.TemporaryDirectory() as tmp:
    config.COMPLAINTS_PATH = Path(tmp) / "complaints.csv"
    config.UPLOAD_DIR = Path(tmp) / "uploads"
    cid = storage.add_complaint(res, Image.new("RGB", (50, 50)))
    assert cid == "CMP-0001" and Path(storage.load().iloc[0]["image_path"]).exists()
    storage.update_statuses({cid: "Resolved"})
    assert storage.load().iloc[0]["status"] == "Resolved"
    storage.seed_demo_data(10)
    assert len(storage.load()) == 11
    storage.clear_demo()
    assert len(storage.load()) == 1

print("All logic tests passed.")
