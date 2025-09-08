import os
import json
import base64
from typing import List, Dict, Tuple


class ChangeApplier:
    """Parses StarCoder output for file changes and applies them safely."""

    JSON_BLOCK_LABEL = "FILE_CHANGES"

    def extract_changes(self, response_text: str) -> Tuple[List[Dict], str]:
        """Extract a JSON changes block from the response.

        Returns (changes, error). If error is non-empty, parsing failed.
        """
        start_token = f"```json {self.JSON_BLOCK_LABEL}"
        end_token = "```"

        start_idx = response_text.find(start_token)
        if start_idx == -1:
            return [], "No FILE_CHANGES json block found."
        start_idx += len(start_token)

        end_idx = response_text.find(end_token, start_idx)
        if end_idx == -1:
            return [], "Unterminated FILE_CHANGES json block."

        json_str = response_text[start_idx:end_idx].strip()
        try:
            parsed = json.loads(json_str)
        except Exception as exc:
            return [], f"Failed to parse FILE_CHANGES json: {exc}"

        changes = parsed.get("changes") or []
        if not isinstance(changes, list):
            return [], "'changes' must be a list."
        return changes, ""

    def apply_changes(self, project_root: str, changes: List[Dict]) -> Tuple[List[str], List[str]]:
        """Apply changes with safe-write semantics.

        Returns (applied_messages, errors).
        """
        applied, errors = [], []
        for change in changes:
            try:
                op = change.get("op") or change.get("operation")
                rel_path = change.get("path")
                content_b64 = change.get("content_b64")
                if not op or not rel_path:
                    errors.append("Missing 'op' or 'path' in change.")
                    continue

                abs_path = os.path.abspath(os.path.join(project_root, rel_path))
                # Ensure path stays within project root
                if not abs_path.startswith(os.path.abspath(project_root) + os.sep):
                    errors.append(f"Path escapes project root: {rel_path}")
                    continue

                if op not in ("write", "create", "overwrite"):
                    errors.append(f"Unsupported op '{op}' for {rel_path}")
                    continue

                if content_b64 is None:
                    errors.append(f"Missing content_b64 for {rel_path}")
                    continue

                try:
                    content_bytes = base64.b64decode(content_b64)
                except Exception as exc:
                    errors.append(f"Base64 decode failed for {rel_path}: {exc}")
                    continue

                os.makedirs(os.path.dirname(abs_path), exist_ok=True)

                backup_path = None
                if os.path.exists(abs_path):
                    backup_path = abs_path + ".bak"
                    try:
                        if os.path.exists(backup_path):
                            os.remove(backup_path)
                        with open(abs_path, "rb") as rf, open(backup_path, "wb") as wf:
                            wf.write(rf.read())
                    except Exception as exc:
                        errors.append(f"Failed to backup {rel_path}: {exc}")
                        continue

                tmp_path = abs_path + ".tmp"
                try:
                    with open(tmp_path, "wb") as tf:
                        tf.write(content_bytes)
                    os.replace(tmp_path, abs_path)
                except Exception as exc:
                    errors.append(f"Failed to write {rel_path}: {exc}")
                    try:
                        if os.path.exists(tmp_path):
                            os.remove(tmp_path)
                    except Exception:
                        pass
                    continue

                applied.append(f"Applied {op} -> {rel_path}")
            except Exception as exc:
                errors.append(f"Unexpected error: {exc}")

        return applied, errors


