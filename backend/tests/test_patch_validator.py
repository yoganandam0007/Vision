import pytest
from pathlib import Path
from app.patching.diff_parser import parse_unified_diff, apply_patch_to_text, DiffParseError
from app.patching.validator import validate_patch_security, PatchValidationError

VALID_DIFF = """--- a/calculator/core.py
+++ b/calculator/core.py
@@ -10,3 +10,6 @@
     def divide(self, a, b):
+        if b == 0:
+            raise ValueError("Cannot divide by zero")
         return a / b
"""

ESCAPING_DIFF = """--- a/../../secret.txt
+++ b/../../secret.txt
@@ -1,1 +1,1 @@
-original
+hacked
"""

def test_parse_valid_diff():
    file_patches = parse_unified_diff(VALID_DIFF)
    assert len(file_patches) == 1
    assert file_patches[0].old_file == "calculator/core.py"
    assert len(file_patches[0].hunks) == 1

def test_apply_patch_to_text():
    orig_text = "def divide(self, a, b):\n    return a / b\n"
    hunks = parse_unified_diff(VALID_DIFF)[0].hunks
    patched = apply_patch_to_text(orig_text, hunks)
    assert 'raise ValueError("Cannot divide by zero")' in patched

def test_patch_security_containment(tmp_path: Path):
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    (workspace / "calculator").mkdir()
    (workspace / "calculator" / "core.py").write_text("def divide(self, a, b): return a / b\n")

    # Valid diff passes
    content_hash, changed = validate_patch_security(VALID_DIFF, workspace)
    assert len(content_hash) == 64
    assert "calculator/core.py" in changed

    # Escaping diff is rejected
    with pytest.raises(PatchValidationError):
        validate_patch_security(ESCAPING_DIFF, workspace)
