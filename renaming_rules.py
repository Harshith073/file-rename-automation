"""
Renaming Rules Module
Implements various renaming patterns and rules for batch file renaming.
"""

import os
import re
from datetime import datetime
from typing import Optional, Dict, Any
from pathlib import Path


class RenamingRule:
    """Base class for renaming rules."""

    def apply(self, filepath: str, index: int, total: int, metadata: Optional[Dict[str, Any]] = None) -> str:
        """
        Apply the renaming rule to generate a new filename.

        Args:
            filepath: Original file path
            index: Index of the file in the batch (0-based)
            total: Total number of files being renamed
            metadata: Optional metadata dictionary

        Returns:
            New filename (not full path)
        """
        raise NotImplementedError


class NumberingRule(RenamingRule):
    """Add sequential numbering to filenames."""

    def __init__(
        self,
        prefix: str = "",
        suffix: str = "",
        start: int = 1,
        padding: int = 3,
        separator: str = "_"
    ):
        """
        Initialize numbering rule.

        Args:
            prefix: Text to add before the number
            suffix: Text to add after the number
            start: Starting number
            padding: Number of digits (zero-padded)
            separator: Separator between parts
        """
        self.prefix = prefix
        self.suffix = suffix
        self.start = start
        self.padding = padding
        self.separator = separator

    def apply(self, filepath: str, index: int, total: int, metadata: Optional[Dict[str, Any]] = None) -> str:
        original_name = os.path.basename(filepath)
        _, ext = os.path.splitext(original_name)

        number = str(self.start + index).zfill(self.padding)
        parts = [p for p in [self.prefix, number, self.suffix] if p]
        new_name = self.separator.join(parts)

        return f"{new_name}{ext}"


class DateRule(RenamingRule):
    """Add date/time information to filenames."""

    def __init__(
        self,
        prefix: str = "",
        suffix: str = "",
        date_format: str = "%Y%m%d",
        use_creation_date: bool = False,
        separator: str = "_"
    ):
        """
        Initialize date rule.

        Args:
            prefix: Text to add before the date
            suffix: Text to add after the date
            date_format: strftime format string
            use_creation_date: Use file creation date (False = modification date)
            separator: Separator between parts
        """
        self.prefix = prefix
        self.suffix = suffix
        self.date_format = date_format
        self.use_creation_date = use_creation_date
        self.separator = separator

    def apply(self, filepath: str, index: int, total: int, metadata: Optional[Dict[str, Any]] = None) -> str:
        original_name = os.path.basename(filepath)
        _, ext = os.path.splitext(original_name)

        stat = os.stat(filepath)
        timestamp = stat.st_ctime if self.use_creation_date else stat.st_mtime
        date_str = datetime.fromtimestamp(timestamp).strftime(self.date_format)

        parts = [p for p in [self.prefix, date_str, self.suffix] if p]
        new_name = self.separator.join(parts)

        return f"{new_name}{ext}"


class RegexRule(RenamingRule):
    """Apply regex-based find and replace operations."""

    def __init__(
        self,
        pattern: str,
        replacement: str,
        case_sensitive: bool = True
    ):
        """
        Initialize regex rule.

        Args:
            pattern: Regex pattern to find
            replacement: Replacement string (supports backreferences)
            case_sensitive: Whether matching is case-sensitive
        """
        self.pattern = pattern
        self.replacement = replacement
        flags = 0 if case_sensitive else re.IGNORECASE
        self.regex = re.compile(pattern, flags)

    def apply(self, filepath: str, index: int, total: int, metadata: Optional[Dict[str, Any]] = None) -> str:
        original_name = os.path.basename(filepath)
        name, ext = os.path.splitext(original_name)

        new_name = self.regex.sub(self.replacement, name)

        return f"{new_name}{ext}"


class TemplateRule(RenamingRule):
    """Apply template-based renaming with placeholders."""

    def __init__(self, template: str, separator: str = "_"):
        """
        Initialize template rule.

        Supported placeholders:
        - {name}: Original filename (without extension)
        - {ext}: File extension
        - {index}: File index (0-based)
        - {index1}: File index (1-based)
        - {total}: Total number of files
        - {date}: Current date (YYYYMMDD)
        - {time}: Current time (HHMMSS)
        - {parent}: Parent directory name

        Args:
            template: Template string with placeholders
            separator: Default separator for joining parts
        """
        self.template = template
        self.separator = separator

    def apply(self, filepath: str, index: int, total: int, metadata: Optional[Dict[str, Any]] = None) -> str:
        original_name = os.path.basename(filepath)
        name, ext = os.path.splitext(original_name)
        parent = os.path.basename(os.path.dirname(filepath))

        now = datetime.now()

        # Build replacement dictionary
        replacements = {
            'name': name,
            'ext': ext.lstrip('.'),
            'index': index,
            'index1': index + 1,
            'total': total,
            'date': now.strftime('%Y%m%d'),
            'time': now.strftime('%H%M%S'),
            'parent': parent,
        }

        # Add custom metadata if provided
        if metadata:
            replacements.update(metadata)

        # Apply template
        new_name = self.template.format(**replacements)

        # Add extension if not in template
        if not new_name.endswith(ext):
            new_name = f"{new_name}{ext}"

        return new_name


class CaseRule(RenamingRule):
    """Change the case of filenames."""

    def __init__(self, mode: str = "lower"):
        """
        Initialize case rule.

        Args:
            mode: One of 'lower', 'upper', 'title', 'capitalize'
        """
        valid_modes = ['lower', 'upper', 'title', 'capitalize']
        if mode not in valid_modes:
            raise ValueError(f"Mode must be one of {valid_modes}")
        self.mode = mode

    def apply(self, filepath: str, index: int, total: int, metadata: Optional[Dict[str, Any]] = None) -> str:
        original_name = os.path.basename(filepath)
        name, ext = os.path.splitext(original_name)

        if self.mode == 'lower':
            new_name = name.lower()
        elif self.mode == 'upper':
            new_name = name.upper()
        elif self.mode == 'title':
            new_name = name.title()
        elif self.mode == 'capitalize':
            new_name = name.capitalize()

        return f"{new_name}{ext}"


class CompositeRule(RenamingRule):
    """Combine multiple rules in sequence."""

    def __init__(self, rules: list):
        """
        Initialize composite rule.

        Args:
            rules: List of RenamingRule instances to apply in order
        """
        self.rules = rules

    def apply(self, filepath: str, index: int, total: int, metadata: Optional[Dict[str, Any]] = None) -> str:
        current_name = os.path.basename(filepath)
        current_path = filepath

        for rule in self.rules:
            # Apply each rule in sequence
            new_name = rule.apply(current_path, index, total, metadata)
            # Update the path for the next rule
            current_path = os.path.join(os.path.dirname(current_path), new_name)

        return os.path.basename(current_path)
