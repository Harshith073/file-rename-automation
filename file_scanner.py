"""
File Scanner Module
Handles directory scanning and file filtering for batch renaming operations.
"""

import os
import re
from typing import List, Optional, Callable


class FileScanner:
    """Scans directories and filters files based on various criteria."""

    def __init__(self, directory: str):
        """
        Initialize the file scanner.

        Args:
            directory: Path to the directory to scan
        """
        if not os.path.exists(directory):
            raise ValueError(f"Directory does not exist: {directory}")
        if not os.path.isdir(directory):
            raise ValueError(f"Path is not a directory: {directory}")

        self.directory = os.path.abspath(directory)

    def scan(
        self,
        pattern: Optional[str] = None,
        extensions: Optional[List[str]] = None,
        recursive: bool = False,
        custom_filter: Optional[Callable[[str], bool]] = None
    ) -> List[str]:
        """
        Scan directory for files matching criteria.

        Args:
            pattern: Regex pattern to match filenames
            extensions: List of file extensions to include (e.g., ['.jpg', '.png'])
            recursive: Whether to scan subdirectories
            custom_filter: Custom function to filter files

        Returns:
            List of absolute file paths matching the criteria
        """
        files = []

        if recursive:
            for root, _, filenames in os.walk(self.directory):
                for filename in filenames:
                    filepath = os.path.join(root, filename)
                    if self._matches_criteria(filepath, filename, pattern, extensions, custom_filter):
                        files.append(filepath)
        else:
            for item in os.listdir(self.directory):
                filepath = os.path.join(self.directory, item)
                if os.path.isfile(filepath):
                    if self._matches_criteria(filepath, item, pattern, extensions, custom_filter):
                        files.append(filepath)

        return sorted(files)

    def _matches_criteria(
        self,
        filepath: str,
        filename: str,
        pattern: Optional[str],
        extensions: Optional[List[str]],
        custom_filter: Optional[Callable[[str], bool]]
    ) -> bool:
        """Check if file matches all specified criteria."""

        # Check pattern
        if pattern and not re.search(pattern, filename):
            return False

        # Check extensions
        if extensions:
            _, ext = os.path.splitext(filename)
            if ext.lower() not in [e.lower() for e in extensions]:
                return False

        # Check custom filter
        if custom_filter and not custom_filter(filepath):
            return False

        return True

    def get_file_info(self, filepath: str) -> dict:
        """
        Get detailed information about a file.

        Args:
            filepath: Path to the file

        Returns:
            Dictionary containing file information
        """
        stat = os.stat(filepath)
        return {
            'path': filepath,
            'name': os.path.basename(filepath),
            'size': stat.st_size,
            'created': stat.st_ctime,
            'modified': stat.st_mtime,
            'extension': os.path.splitext(filepath)[1]
        }
