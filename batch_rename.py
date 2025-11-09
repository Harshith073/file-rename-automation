#!/usr/bin/env python3
"""
Batch File Renaming Utility
A powerful command-line tool for renaming multiple files using pattern-based logic.
"""

import argparse
import sys
import os
from typing import Optional
from file_scanner import FileScanner
from renaming_rules import (
    NumberingRule, DateRule, RegexRule, TemplateRule,
    CaseRule, CompositeRule
)
from renamer import BatchRenamer


class Colors:
    """ANSI color codes for terminal output."""
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


def print_banner():
    """Print application banner."""
    print(f"{Colors.HEADER}{Colors.BOLD}")
    print("╔══════════════════════════════════════════════════════════╗")
    print("║     Batch File Renaming Utility                          ║")
    print("║     Pattern-based file renaming made easy                ║")
    print("╚══════════════════════════════════════════════════════════╝")
    print(f"{Colors.ENDC}")


def print_preview_table(preview_data):
    """Print a formatted preview table."""
    if not preview_data:
        print(f"{Colors.WARNING}No files to rename{Colors.ENDC}")
        return

    print(f"\n{Colors.BOLD}Preview of changes:{Colors.ENDC}\n")
    print(f"{'Old Name':<40} {'New Name':<40} {'Status':<20}")
    print("-" * 100)

    for old_name, new_name, status in preview_data:
        # Truncate long names
        old_display = old_name[:37] + "..." if len(old_name) > 40 else old_name
        new_display = new_name[:37] + "..." if len(new_name) > 40 else new_name

        # Color code status
        if "OK" in status:
            status_colored = f"{Colors.OKGREEN}{status}{Colors.ENDC}"
        elif "WARNING" in status:
            status_colored = f"{Colors.WARNING}{status}{Colors.ENDC}"
        elif "CONFLICT" in status or "ERROR" in status:
            status_colored = f"{Colors.FAIL}{status}{Colors.ENDC}"
        elif "SKIP" in status:
            status_colored = f"{Colors.OKCYAN}{status}{Colors.ENDC}"
        else:
            status_colored = status

        print(f"{old_display:<40} {new_display:<40} {status_colored}")

    print()


def confirm_action(message: str = "Proceed with renaming?") -> bool:
    """Prompt user for confirmation."""
    response = input(f"{Colors.WARNING}{message} (yes/no): {Colors.ENDC}").strip().lower()
    return response in ['yes', 'y']


def create_rule_from_args(args):
    """Create a renaming rule based on command-line arguments."""
    rules = []

    # Add case rule if specified
    if args.case:
        rules.append(CaseRule(mode=args.case))

    # Add regex rule if specified
    if args.regex and args.replace is not None:
        rules.append(RegexRule(
            pattern=args.regex,
            replacement=args.replace,
            case_sensitive=args.case_sensitive
        ))

    # Add template rule if specified
    if args.template:
        rules.append(TemplateRule(template=args.template))
    # Add date rule if specified
    elif args.date:
        rules.append(DateRule(
            prefix=args.prefix or "",
            suffix=args.suffix or "",
            date_format=args.date_format,
            use_creation_date=args.creation_date
        ))
    # Add numbering rule if specified
    elif args.number:
        rules.append(NumberingRule(
            prefix=args.prefix or "",
            suffix=args.suffix or "",
            start=args.start,
            padding=args.padding
        ))

    # If no rules specified, return None
    if not rules:
        return None

    # Return single rule or composite rule
    return rules[0] if len(rules) == 1 else CompositeRule(rules)


def handle_rename_command(args):
    """Handle the rename command."""
    try:
        # Initialize scanner
        scanner = FileScanner(args.directory)

        # Scan for files
        files = scanner.scan(
            pattern=args.filter,
            extensions=args.extensions.split(',') if args.extensions else None,
            recursive=args.recursive
        )

        if not files:
            print(f"{Colors.WARNING}No files found matching the criteria{Colors.ENDC}")
            return

        print(f"{Colors.OKGREEN}Found {len(files)} file(s){Colors.ENDC}")

        # Create renaming rule
        rule = create_rule_from_args(args)
        if not rule:
            print(f"{Colors.FAIL}Error: No renaming rule specified{Colors.ENDC}")
            print("Use --number, --date, --template, --regex, or --case")
            return

        # Initialize renamer
        renamer = BatchRenamer()

        # Prepare operations
        operations = renamer.prepare_rename(files, rule)

        # Show preview
        preview_data = renamer.preview(operations)
        print_preview_table(preview_data)

        # Check for issues
        has_errors = any("CONFLICT" in status or "ERROR" in status
                        for _, _, status in preview_data)

        if has_errors:
            print(f"{Colors.FAIL}Cannot proceed due to conflicts or errors{Colors.ENDC}")
            return

        # Execute if not preview-only
        if not args.preview:
            if not args.yes and not confirm_action():
                print(f"{Colors.WARNING}Operation cancelled{Colors.ENDC}")
                return

            successful, failed, errors = renamer.execute(save_history=not args.no_history)

            if errors:
                print(f"\n{Colors.WARNING}Errors occurred:{Colors.ENDC}")
                for error in errors:
                    print(f"  - {error}")

            print(f"\n{Colors.OKGREEN}Successfully renamed {successful} file(s){Colors.ENDC}")
            if failed > 0:
                print(f"{Colors.FAIL}Failed to rename {failed} file(s){Colors.ENDC}")

    except Exception as e:
        print(f"{Colors.FAIL}Error: {str(e)}{Colors.ENDC}")
        if args.verbose:
            import traceback
            traceback.print_exc()


def handle_undo_command(args):
    """Handle the undo command."""
    try:
        renamer = BatchRenamer()

        if args.list:
            # Show history
            history = renamer.get_history_summary(limit=20)
            if not history:
                print(f"{Colors.WARNING}No rename history found{Colors.ENDC}")
                return

            print(f"\n{Colors.BOLD}Recent rename operations:{Colors.ENDC}\n")
            print(f"{'ID':<5} {'Timestamp':<25} {'Files Renamed':<15}")
            print("-" * 50)

            for item in history:
                print(f"{item['id']:<5} {item['timestamp']:<25} {item['count']:<15}")
            print()
        else:
            # Undo last operation
            if not args.yes and not confirm_action("Undo last rename operation?"):
                print(f"{Colors.WARNING}Operation cancelled{Colors.ENDC}")
                return

            successful, failed, errors = renamer.undo_last()

            if errors:
                print(f"\n{Colors.WARNING}Messages:{Colors.ENDC}")
                for error in errors:
                    print(f"  - {error}")

            if successful > 0:
                print(f"\n{Colors.OKGREEN}Successfully undid {successful} rename(s){Colors.ENDC}")
            if failed > 0:
                print(f"{Colors.WARNING}Could not undo {failed} rename(s){Colors.ENDC}")

    except Exception as e:
        print(f"{Colors.FAIL}Error: {str(e)}{Colors.ENDC}")
        if args.verbose:
            import traceback
            traceback.print_exc()


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Batch File Renaming Utility - Rename multiple files with pattern-based logic',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Number files with prefix "photo"
  python batch_rename.py rename --directory ./photos --number --prefix photo --start 1

  # Add date to filenames
  python batch_rename.py rename --directory ./docs --date --prefix document --date-format "%%Y-%%m-%%d"

  # Use template with multiple placeholders
  python batch_rename.py rename --directory ./images --template "{date}_{name}_{index1}"

  # Regex find and replace
  python batch_rename.py rename --directory ./files --regex "old_pattern" --replace "new_pattern"

  # Convert to lowercase
  python batch_rename.py rename --directory ./files --case lower

  # Preview only (don't rename)
  python batch_rename.py rename --directory ./files --number --preview

  # Undo last operation
  python batch_rename.py undo

  # View rename history
  python batch_rename.py undo --list
        """
    )

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # Rename command
    rename_parser = subparsers.add_parser('rename', help='Rename files')
    rename_parser.add_argument('--directory', '-d', default='.', help='Directory to process (default: current)')
    rename_parser.add_argument('--filter', '-f', help='Regex pattern to filter files')
    rename_parser.add_argument('--extensions', '-e', help='Comma-separated list of extensions (e.g., .jpg,.png)')
    rename_parser.add_argument('--recursive', '-r', action='store_true', help='Process subdirectories recursively')

    # Renaming rules
    rule_group = rename_parser.add_argument_group('renaming rules')
    rule_group.add_argument('--number', '-n', action='store_true', help='Add sequential numbering')
    rule_group.add_argument('--date', action='store_true', help='Add date to filenames')
    rule_group.add_argument('--template', '-t', help='Use template with placeholders')
    rule_group.add_argument('--regex', help='Regex pattern to find')
    rule_group.add_argument('--replace', help='Replacement string for regex')
    rule_group.add_argument('--case', choices=['lower', 'upper', 'title', 'capitalize'], help='Change case')

    # Options
    options_group = rename_parser.add_argument_group('options')
    options_group.add_argument('--prefix', '-p', help='Prefix for new names')
    options_group.add_argument('--suffix', '-s', help='Suffix for new names')
    options_group.add_argument('--start', type=int, default=1, help='Starting number (default: 1)')
    options_group.add_argument('--padding', type=int, default=3, help='Number padding (default: 3)')
    options_group.add_argument('--date-format', default='%Y%m%d', help='Date format (default: %%Y%%m%%d)')
    options_group.add_argument('--creation-date', action='store_true', help='Use creation date instead of modified')
    options_group.add_argument('--case-sensitive', action='store_true', help='Case-sensitive regex matching')

    # Execution options
    exec_group = rename_parser.add_argument_group('execution options')
    exec_group.add_argument('--preview', action='store_true', help='Preview only, do not rename')
    exec_group.add_argument('--yes', '-y', action='store_true', help='Skip confirmation prompt')
    exec_group.add_argument('--no-history', action='store_true', help='Do not save to history')
    exec_group.add_argument('--verbose', '-v', action='store_true', help='Verbose output')

    # Undo command
    undo_parser = subparsers.add_parser('undo', help='Undo last rename operation')
    undo_parser.add_argument('--list', '-l', action='store_true', help='Show rename history')
    undo_parser.add_argument('--yes', '-y', action='store_true', help='Skip confirmation prompt')
    undo_parser.add_argument('--verbose', '-v', action='store_true', help='Verbose output')

    args = parser.parse_args()

    if not args.command:
        print_banner()
        parser.print_help()
        return

    # Handle commands
    if args.command == 'rename':
        handle_rename_command(args)
    elif args.command == 'undo':
        handle_undo_command(args)


if __name__ == '__main__':
    main()
