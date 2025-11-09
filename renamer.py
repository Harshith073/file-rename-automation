"""
Renamer Module
Core renaming engine with preview and undo functionality.
"""

import os
import json
import shutil
from typing import List, Dict, Tuple, Optional
from datetime import datetime
from renaming_rules import RenamingRule


class RenameOperation:
    """Represents a single file rename operation."""

    def __init__(self, old_path: str, new_path: str):
        self.old_path = old_path
        self.new_path = new_path
        self.old_name = os.path.basename(old_path)
        self.new_name = os.path.basename(new_path)
        self.executed = False
        self.timestamp = None

    def to_dict(self) -> dict:
        """Convert operation to dictionary for serialization."""
        return {
            'old_path': self.old_path,
            'new_path': self.new_path,
            'old_name': self.old_name,
            'new_name': self.new_name,
            'executed': self.executed,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        }

    @staticmethod
    def from_dict(data: dict) -> 'RenameOperation':
        """Create operation from dictionary."""
        op = RenameOperation(data['old_path'], data['new_path'])
        op.executed = data['executed']
        if data['timestamp']:
            op.timestamp = datetime.fromisoformat(data['timestamp'])
        return op


class BatchRenamer:
    """Handles batch file renaming operations with preview and undo support."""

    def __init__(self, history_file: str = ".rename_history.json"):
        """
        Initialize the batch renamer.

        Args:
            history_file: Path to the history file for undo operations
        """
        self.history_file = history_file
        self.current_operations: List[RenameOperation] = []

    def prepare_rename(
        self,
        files: List[str],
        rule: RenamingRule,
        metadata: Optional[Dict[str, any]] = None
    ) -> List[RenameOperation]:
        """
        Prepare rename operations without executing them.

        Args:
            files: List of file paths to rename
            rule: Renaming rule to apply
            metadata: Optional metadata to pass to the rule

        Returns:
            List of RenameOperation objects
        """
        operations = []
        total = len(files)

        for index, filepath in enumerate(files):
            if not os.path.exists(filepath):
                continue

            directory = os.path.dirname(filepath)
            new_name = rule.apply(filepath, index, total, metadata)
            new_path = os.path.join(directory, new_name)

            operations.append(RenameOperation(filepath, new_path))

        self.current_operations = operations
        return operations

    def preview(self, operations: Optional[List[RenameOperation]] = None) -> List[Tuple[str, str, str]]:
        """
        Generate a preview of rename operations.

        Args:
            operations: Operations to preview (uses current_operations if None)

        Returns:
            List of tuples (old_name, new_name, status)
        """
        if operations is None:
            operations = self.current_operations

        preview_data = []
        seen_names = {}

        for op in operations:
            status = "OK"

            # Check for conflicts
            if op.new_path in seen_names:
                status = f"CONFLICT: Duplicate target name"
            elif os.path.exists(op.new_path) and op.new_path != op.old_path:
                status = "WARNING: Target file already exists"
            elif op.old_name == op.new_name:
                status = "SKIP: No change"

            seen_names[op.new_path] = op.old_path
            preview_data.append((op.old_name, op.new_name, status))

        return preview_data

    def execute(
        self,
        operations: Optional[List[RenameOperation]] = None,
        dry_run: bool = False,
        save_history: bool = True
    ) -> Tuple[int, int, List[str]]:
        """
        Execute rename operations.

        Args:
            operations: Operations to execute (uses current_operations if None)
            dry_run: If True, don't actually rename files
            save_history: If True, save operations to history for undo

        Returns:
            Tuple of (successful_count, failed_count, error_messages)
        """
        if operations is None:
            operations = self.current_operations

        successful = 0
        failed = 0
        errors = []

        # Detect conflicts
        conflicts = self._detect_conflicts(operations)
        if conflicts:
            errors.append(f"Cannot proceed: {len(conflicts)} naming conflicts detected")
            return 0, len(operations), errors

        if dry_run:
            return len(operations), 0, ["Dry run - no files were renamed"]

        for op in operations:
            try:
                # Skip if no change
                if op.old_path == op.new_path:
                    continue

                # Skip if source doesn't exist
                if not os.path.exists(op.old_path):
                    errors.append(f"Source file not found: {op.old_name}")
                    failed += 1
                    continue

                # Rename the file
                os.rename(op.old_path, op.new_path)
                op.executed = True
                op.timestamp = datetime.now()
                successful += 1

            except Exception as e:
                errors.append(f"Failed to rename {op.old_name}: {str(e)}")
                failed += 1

        # Save to history
        if save_history and successful > 0:
            self._save_to_history([op for op in operations if op.executed])

        return successful, failed, errors

    def undo_last(self) -> Tuple[int, int, List[str]]:
        """
        Undo the last batch rename operation.

        Returns:
            Tuple of (successful_count, failed_count, error_messages)
        """
        history = self._load_history()

        if not history:
            return 0, 0, ["No operations to undo"]

        last_batch = history[-1]
        operations = [RenameOperation.from_dict(op) for op in last_batch['operations']]

        successful = 0
        failed = 0
        errors = []

        # Reverse the operations
        for op in reversed(operations):
            try:
                # Only undo if the new file exists and old one doesn't
                if os.path.exists(op.new_path) and not os.path.exists(op.old_path):
                    os.rename(op.new_path, op.old_path)
                    successful += 1
                else:
                    errors.append(f"Cannot undo: {op.new_name} (file state changed)")
                    failed += 1
            except Exception as e:
                errors.append(f"Failed to undo {op.new_name}: {str(e)}")
                failed += 1

        # Remove the last batch from history
        if successful > 0:
            history.pop()
            self._write_history(history)

        return successful, failed, errors

    def _detect_conflicts(self, operations: List[RenameOperation]) -> List[str]:
        """Detect naming conflicts in operations."""
        conflicts = []
        seen = {}

        for op in operations:
            if op.new_path in seen:
                conflicts.append(f"Duplicate target: {op.new_name}")
            seen[op.new_path] = op

        return conflicts

    def _save_to_history(self, operations: List[RenameOperation]):
        """Save operations to history file."""
        history = self._load_history()

        batch = {
            'timestamp': datetime.now().isoformat(),
            'operations': [op.to_dict() for op in operations]
        }

        history.append(batch)

        # Keep only last 50 batches
        if len(history) > 50:
            history = history[-50:]

        self._write_history(history)

    def _load_history(self) -> List[dict]:
        """Load history from file."""
        if not os.path.exists(self.history_file):
            return []

        try:
            with open(self.history_file, 'r') as f:
                return json.load(f)
        except Exception:
            return []

    def _write_history(self, history: List[dict]):
        """Write history to file."""
        try:
            with open(self.history_file, 'w') as f:
                json.dump(history, f, indent=2)
        except Exception as e:
            print(f"Warning: Could not save history: {e}")

    def get_history_summary(self, limit: int = 10) -> List[dict]:
        """
        Get a summary of recent rename operations.

        Args:
            limit: Maximum number of batches to return

        Returns:
            List of batch summaries
        """
        history = self._load_history()
        recent = history[-limit:] if len(history) > limit else history

        summaries = []
        for i, batch in enumerate(reversed(recent), 1):
            summaries.append({
                'id': len(history) - i + 1,
                'timestamp': batch['timestamp'],
                'count': len(batch['operations'])
            })

        return summaries
