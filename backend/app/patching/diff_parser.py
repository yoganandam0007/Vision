import re
from pathlib import Path
from typing import List, Dict, Tuple

class DiffParseError(Exception):
    pass

class UnifiedDiffHunk:
    def __init__(self, old_start: int, old_len: int, new_start: int, new_len: int, lines: List[str]):
        self.old_start = old_start
        self.old_len = old_len
        self.new_start = new_start
        self.new_len = new_len
        self.lines = lines

class FilePatch:
    def __init__(self, old_file: str, new_file: str, hunks: List[UnifiedDiffHunk]):
        self.old_file = old_file
        self.new_file = new_file
        self.hunks = hunks

def parse_unified_diff(diff_text: str) -> List[FilePatch]:
    """Parses a unified diff string into FilePatch objects."""
    if not diff_text or not diff_text.strip():
        raise DiffParseError("Diff content is empty")

    file_patches: List[FilePatch] = []
    lines = diff_text.splitlines()
    i = 0
    
    current_old_file = None
    current_new_file = None
    current_hunks: List[UnifiedDiffHunk] = []
    
    hunk_header_regex = re.compile(r"^@@\s+-(\d+)(?:,(\d+))?\s+\+(\d+)(?:,(\d+))?\s+@@")

    while i < len(lines):
        line = lines[i]
        
        if line.startswith("--- "):
            # Start of a file patch
            if current_old_file and current_hunks:
                file_patches.append(FilePatch(current_old_file, current_new_file or current_old_file, current_hunks))
                current_hunks = []
            
            raw_path = line[4:].strip()
            # Remove a/ prefix if present
            current_old_file = raw_path[2:] if raw_path.startswith("a/") or raw_path.startswith("b/") else raw_path
            i += 1
            if i < len(lines) and lines[i].startswith("+++ "):
                raw_new_path = lines[i][4:].strip()
                current_new_file = raw_new_path[2:] if raw_new_path.startswith("a/") or raw_new_path.startswith("b/") else raw_new_path
                i += 1
            continue

        match = hunk_header_regex.match(line)
        if match:
            old_start = int(match.group(1))
            old_len = int(match.group(2)) if match.group(2) else 1
            new_start = int(match.group(3))
            new_len = int(match.group(4)) if match.group(4) else 1
            
            hunk_lines = []
            i += 1
            while i < len(lines) and not lines[i].startswith("--- ") and not hunk_header_regex.match(lines[i]):
                hunk_lines.append(lines[i])
                i += 1
            
            current_hunks.append(UnifiedDiffHunk(old_start, old_len, new_start, new_len, hunk_lines))
            continue
        
        i += 1

    if current_old_file and current_hunks:
        file_patches.append(FilePatch(current_old_file, current_new_file or current_old_file, current_hunks))

    if not file_patches:
        raise DiffParseError("No valid file hunks found in unified diff")

    return file_patches

def apply_patch_to_text(original_text: str, hunks: List[UnifiedDiffHunk]) -> str:
    """Applies unified diff hunks to original text content."""
    lines = original_text.splitlines()
    output_lines = []
    
    current_line_idx = 0  # 0-indexed in original lines
    
    for hunk in hunks:
        hunk_old_start_0 = hunk.old_start - 1  # convert 1-based to 0-based
        
        # Copy untouched lines up to hunk start
        while current_line_idx < hunk_old_start_0 and current_line_idx < len(lines):
            output_lines.append(lines[current_line_idx])
            current_line_idx += 1
            
        for hline in hunk.lines:
            if not hline:
                # empty context line
                if current_line_idx < len(lines):
                    output_lines.append(lines[current_line_idx])
                    current_line_idx += 1
                continue
                
            prefix = hline[0]
            content = hline[1:]
            
            if prefix == " ":
                # Context line
                if current_line_idx < len(lines):
                    output_lines.append(lines[current_line_idx])
                    current_line_idx += 1
                else:
                    output_lines.append(content)
            elif prefix == "+":
                # Added line
                output_lines.append(content)
            elif prefix == "-":
                # Removed line - advance original cursor without copying
                current_line_idx += 1
            else:
                # Unprefixed context line
                output_lines.append(hline)
                current_line_idx += 1
                
    # Copy remaining lines after last hunk
    while current_line_idx < len(lines):
        output_lines.append(lines[current_line_idx])
        current_line_idx += 1

    return "\n".join(output_lines)
