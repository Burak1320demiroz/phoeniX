import os
import json
import base64
import difflib
from typing import List, Dict, Tuple, Optional


class ChangeApplier:
    """Parses StarCoder output for file changes and applies them safely."""

    JSON_BLOCK_LABEL = "FILE_CHANGES"

    def extract_changes(self, response_text: str) -> Tuple[List[Dict], str]:
        """Extract a JSON changes block from the response.

        Returns (changes, error). If error is non-empty, parsing failed.
        """
        # Try multiple patterns to find JSON block
        patterns = [
            f"```json {self.JSON_BLOCK_LABEL}",
            "```json FILE_CHANGES",
            "```json",
            "{"
        ]
        
        json_str = ""
        for pattern in patterns:
            if pattern == "{":
                # Look for JSON object starting with {
                start_idx = response_text.find(pattern)
                if start_idx != -1:
                    # Find the matching closing brace
                    brace_count = 0
                    end_idx = start_idx
                    for i, char in enumerate(response_text[start_idx:], start_idx):
                        if char == '{':
                            brace_count += 1
                        elif char == '}':
                            brace_count -= 1
                            if brace_count == 0:
                                end_idx = i + 1
                                break
                    if brace_count == 0:
                        json_str = response_text[start_idx:end_idx].strip()
                        break
            else:
                start_token = pattern
                end_token = "```"
                
                start_idx = response_text.find(start_token)
                if start_idx != -1:
                    start_idx += len(start_token)
                    end_idx = response_text.find(end_token, start_idx)
                    if end_idx != -1:
                        json_str = response_text[start_idx:end_idx].strip()
                        break
        
        if not json_str:
            return [], "No JSON block found in response."
        
        try:
            parsed = json.loads(json_str)
        except Exception as exc:
            # Try to fix common JSON issues
            try:
                # Fix unescaped newlines and other control characters in base64 strings
                import re
                def fix_base64(match):
                    content = match.group(1)
                    # Replace control characters with escaped versions
                    fixed_content = content.replace(chr(10), "\\n").replace(chr(13), "\\r").replace(chr(9), "\\t")
                    # Escape quotes and backslashes
                    fixed_content = fixed_content.replace('\\', '\\\\').replace('"', '\\"')
                    return f'"content_b64": "{fixed_content}"'
                
                # Find and fix base64 content
                fixed_json = re.sub(r'"content_b64":\s*"([^"]*(?:"[^"]*)*)"', fix_base64, json_str, flags=re.DOTALL)
                parsed = json.loads(fixed_json)
            except Exception as exc2:
                # Last resort: try to extract just the base64 content manually
                try:
                    import re
                    base64_match = re.search(r'"content_b64":\s*"([^"]*(?:"[^"]*)*)"', json_str, flags=re.DOTALL)
                    if base64_match:
                        # Create a simple JSON with the base64 content
                        content = base64_match.group(1)
                        fixed_content = content.replace(chr(10), "\\n").replace(chr(13), "\\r").replace(chr(9), "\\t")
                        fixed_content = fixed_content.replace("\\", "\\\\").replace('"', '\\"')
                        simple_json = f'{{"changes": [{{"op": "write", "path": "deneme.py", "content_b64": "{fixed_content}"}}]}}'
                        parsed = json.loads(simple_json)
                    else:
                        return [], f"Failed to parse JSON: {exc} (also failed to fix: {exc2})"
                except Exception as exc3:
                    return [], f"Failed to parse JSON: {exc} (also failed to fix: {exc2}, manual fix failed: {exc3})"

        changes = parsed.get("changes") or []
        if not isinstance(changes, list):
            return [], "'changes' must be a list."
        return changes, ""

    def generate_diff_preview(self, project_root: str, changes: List[Dict]) -> List[Dict]:
        """Generate diff preview for changes without applying them.
        
        Returns list of diff info dictionaries with:
        - file_path: relative path to file
        - old_content: current file content (if exists)
        - new_content: new file content
        - diff_html: HTML formatted diff
        - diff_text: text formatted diff
        """
        diff_previews = []
        
        for change in changes:
            try:
                op = change.get("op") or change.get("operation")
                rel_path = change.get("path")
                content_b64 = change.get("content_b64")
                
                if not rel_path:
                    continue
                    
                if op not in ["write", "create"]:
                    continue
                    
                # Decode new content
                try:
                    new_content = base64.b64decode(content_b64).decode('utf-8')
                except Exception:
                    # If base64 decode fails, treat as plain text (AI sometimes doesn't encode properly)
                    try:
                        new_content = content_b64
                    except Exception:
                        continue
                
                # Get current content if file exists
                full_path = os.path.join(project_root, rel_path)
                old_content = ""
                if os.path.exists(full_path):
                    try:
                        with open(full_path, 'r', encoding='utf-8') as f:
                            old_content = f.read()
                    except Exception:
                        old_content = ""
                
                # Generate diff
                diff_text = self._generate_text_diff(old_content, new_content, rel_path)
                diff_html = self._generate_html_diff(old_content, new_content, rel_path)
                
                diff_previews.append({
                    'file_path': rel_path,
                    'old_content': old_content,
                    'new_content': new_content,
                    'diff_html': diff_html,
                    'diff_text': diff_text,
                    'operation': op
                })
                
            except Exception as e:
                continue
                
        return diff_previews

    def _generate_text_diff(self, old_content: str, new_content: str, file_path: str) -> str:
        """Generate text-based diff."""
        old_lines = old_content.splitlines(keepends=True)
        new_lines = new_content.splitlines(keepends=True)
        
        diff = difflib.unified_diff(
            old_lines, new_lines,
            fromfile=f"a/{file_path}",
            tofile=f"b/{file_path}",
            lineterm=""
        )
        
        return ''.join(diff)

    def _generate_html_diff(self, old_content: str, new_content: str, file_path: str) -> str:
        """Generate HTML-based diff."""
        old_lines = old_content.splitlines(keepends=True)
        new_lines = new_content.splitlines(keepends=True)
        
        differ = difflib.HtmlDiff()
        html_diff = differ.make_file(
            old_lines, new_lines,
            fromdesc=f"Current: {file_path}",
            todesc=f"New: {file_path}",
            context=True,
            numlines=3
        )
        
        return html_diff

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
                    # If base64 decode fails, treat as plain text (AI sometimes doesn't encode properly)
                    try:
                        content_bytes = content_b64.encode('utf-8')
                    except Exception as exc2:
                        errors.append(f"Base64 decode failed for {rel_path}: {exc} (also failed as plain text: {exc2})")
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


