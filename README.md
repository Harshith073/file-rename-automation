# Batch File Renaming Utility

A powerful, flexible command-line tool for batch renaming files using pattern-based logic. Perfect for photographers, developers, and archivists managing large directories.

## Features

- **Multiple Renaming Patterns**
  - Sequential numbering with customizable padding
  - Date/time stamps (creation or modification)
  - Regex-based find and replace
  - Template-based renaming with placeholders
  - Case conversion (lower, upper, title, capitalize)

- **Safety Features**
  - Preview mode to see changes before applying
  - Conflict detection (duplicate names)
  - Undo functionality with history tracking
  - Detailed error reporting

- **Flexible File Selection**
  - Filter by file extensions
  - Regex pattern matching
  - Recursive directory scanning
  - Custom filtering logic

- **No External Dependencies**
  - Built entirely with Python standard library (os, re, json, datetime)
  - Works offline - no internet required
  - Cross-platform (Windows, macOS, Linux)

## Installation

1. Clone or download this repository
2. Ensure Python 3.6+ is installed
3. No additional packages needed!

```bash
# Make the script executable (Linux/macOS)
chmod +x batch_rename.py

# Or run with python
python batch_rename.py --help
```

## Quick Start

### Basic Examples

**1. Number files sequentially**
```bash
python batch_rename.py rename --directory ./photos --number --prefix photo --start 1
# Result: photo_001.jpg, photo_002.jpg, photo_003.jpg
```

**2. Add date to filenames**
```bash
python batch_rename.py rename --directory ./documents --date --prefix doc --date-format "%Y-%m-%d"
# Result: doc_2025-11-09.pdf
```

**3. Use templates with multiple placeholders**
```bash
python batch_rename.py rename --directory ./images --template "{date}_{name}_{index1}"
# Result: 20251109_original_name_1.jpg
```

**4. Find and replace with regex**
```bash
python batch_rename.py rename --directory ./files --regex "old_name" --replace "new_name"
# Result: Replaces "old_name" with "new_name" in all filenames
```

**5. Convert filenames to lowercase**
```bash
python batch_rename.py rename --directory ./files --case lower
# Result: MyFile.TXT -> myfile.txt
```

**6. Preview changes without renaming**
```bash
python batch_rename.py rename --directory ./files --number --preview
# Shows what would change without actually renaming
```

## Detailed Usage

### Commands

#### `rename` - Rename files

```bash
python batch_rename.py rename [OPTIONS]
```

**Directory Options:**
- `--directory, -d PATH` - Directory to process (default: current directory)
- `--recursive, -r` - Process subdirectories recursively
- `--filter, -f PATTERN` - Regex pattern to filter files
- `--extensions, -e EXT` - Comma-separated extensions (e.g., `.jpg,.png`)

**Renaming Rules:**
- `--number, -n` - Add sequential numbering
- `--date` - Add date to filenames
- `--template, -t TEMPLATE` - Use template with placeholders
- `--regex PATTERN` - Regex pattern to find
- `--replace TEXT` - Replacement string for regex
- `--case {lower,upper,title,capitalize}` - Change case

**Numbering Options:**
- `--prefix, -p TEXT` - Prefix for new names
- `--suffix, -s TEXT` - Suffix for new names
- `--start NUM` - Starting number (default: 1)
- `--padding NUM` - Number padding (default: 3)

**Date Options:**
- `--date-format FORMAT` - Date format string (default: %Y%m%d)
- `--creation-date` - Use creation date instead of modified date

**Execution Options:**
- `--preview` - Preview only, don't rename
- `--yes, -y` - Skip confirmation prompt
- `--no-history` - Don't save to history
- `--verbose, -v` - Verbose output

#### `undo` - Undo last rename operation

```bash
python batch_rename.py undo [OPTIONS]
```

**Options:**
- `--list, -l` - Show rename history
- `--yes, -y` - Skip confirmation prompt
- `--verbose, -v` - Verbose output

### Template Placeholders

When using `--template`, you can use these placeholders:

- `{name}` - Original filename (without extension)
- `{ext}` - File extension
- `{index}` - File index (0-based)
- `{index1}` - File index (1-based)
- `{total}` - Total number of files
- `{date}` - Current date (YYYYMMDD)
- `{time}` - Current time (HHMMSS)
- `{parent}` - Parent directory name

**Example:**
```bash
python batch_rename.py rename -d ./photos -t "vacation_{date}_{index1:03d}"
# Result: vacation_20251109_001.jpg
```

### Date Format Strings

Common date format patterns:

- `%Y` - Year (4 digits)
- `%m` - Month (01-12)
- `%d` - Day (01-31)
- `%H` - Hour (00-23)
- `%M` - Minute (00-59)
- `%S` - Second (00-59)

**Examples:**
- `%Y%m%d` → 20251109
- `%Y-%m-%d` → 2025-11-09
- `%Y%m%d_%H%M%S` → 20251109_143022

## Advanced Examples

### Example 1: Organize Photo Collection

```bash
# Rename all JPG files with date and sequential number
python batch_rename.py rename \
  --directory ./photos \
  --extensions .jpg,.jpeg \
  --template "{date}_photo_{index1}" \
  --preview

# If preview looks good, run without --preview
python batch_rename.py rename \
  --directory ./photos \
  --extensions .jpg,.jpeg \
  --template "{date}_photo_{index1}"
```

### Example 2: Clean Up Downloaded Files

```bash
# Remove common download prefixes like "Copy of" or "download_"
python batch_rename.py rename \
  --directory ./downloads \
  --regex "^(Copy of |download_|tmp_)" \
  --replace "" \
  --preview
```

### Example 3: Standardize Case and Format

```bash
# Convert all files to lowercase and replace spaces with underscores
python batch_rename.py rename \
  --directory ./documents \
  --case lower

python batch_rename.py rename \
  --directory ./documents \
  --regex " " \
  --replace "_"
```

### Example 4: Archive with Timestamps

```bash
# Add modification date and time to archive files
python batch_rename.py rename \
  --directory ./backups \
  --date \
  --date-format "%Y%m%d_%H%M%S" \
  --prefix "backup" \
  --extensions .zip,.tar.gz
```

### Example 5: Rename with Complex Patterns

```bash
# Extract and reformat date patterns in filenames
# e.g., "image_2025_11_09.jpg" -> "20251109_image.jpg"
python batch_rename.py rename \
  --directory ./images \
  --regex "(.+?)_(\d{4})_(\d{2})_(\d{2})" \
  --replace "\2\3\4_\1"
```

## Undo Operations

The utility keeps a history of rename operations (stored in `.rename_history.json`).

```bash
# View rename history
python batch_rename.py undo --list

# Undo the last rename operation
python batch_rename.py undo

# Undo without confirmation
python batch_rename.py undo --yes
```

**Note:** Undo only works if:
- The renamed files still exist
- The original filenames are available
- The files haven't been modified externally

## Project Structure

```
file-rename-automation/
├── batch_rename.py          # Main CLI interface
├── file_scanner.py          # Directory scanning and filtering
├── renaming_rules.py        # Renaming pattern implementations
├── renamer.py               # Core renaming engine
├── README.md                # This file
└── .rename_history.json     # Undo history (auto-generated)
```

## Use Cases

### For Photographers
- Rename photos with shoot date and sequence numbers
- Organize event photos with consistent naming
- Add metadata like location or client name

### For Developers
- Standardize source code filenames
- Rename test files with consistent patterns
- Organize build artifacts

### For Archivists
- Add timestamps to archived documents
- Standardize naming conventions across collections
- Organize large file collections efficiently

## Error Handling

The utility includes comprehensive error handling:

- **Conflict Detection**: Prevents creating duplicate filenames
- **Validation**: Checks for file existence and permissions
- **Preview Mode**: Always preview changes first
- **Detailed Errors**: Clear error messages for troubleshooting
- **Safe Undo**: Validates state before undoing operations

## Tips and Best Practices

1. **Always Preview First**: Use `--preview` to check changes before applying
2. **Start Small**: Test on a small subset before batch renaming
3. **Use Undo**: Keep history enabled for easy rollback
4. **Backup Important Files**: Consider backing up before major renames
5. **Filter Carefully**: Use `--filter` and `--extensions` to target specific files
6. **Test Regex**: Test regex patterns on a few files first

## Limitations

- Cannot rename files across different directories (files stay in their original locations)
- Undo history limited to last 50 operations
- Case-sensitive filesystems may have naming conflicts
- Some special characters may not be supported by all filesystems

## Troubleshooting

**Problem**: "Permission denied" errors
- **Solution**: Ensure you have write permissions to the directory

**Problem**: "Naming conflicts detected"
- **Solution**: Check preview output for duplicate target names, adjust your pattern

**Problem**: Undo doesn't work
- **Solution**: Files may have been moved or deleted. Check if files exist in expected locations

**Problem**: Regex not matching
- **Solution**: Use `--verbose` flag and test pattern on individual files first

## Contributing

This is a standalone utility built for educational and practical purposes. Feel free to:
- Report issues or bugs
- Suggest new features
- Submit improvements
- Fork and customize for your needs

## License

This project is open source and available for use in any context.

## Author

Built with Python using only standard libraries (os, re, json, datetime) for maximum portability and offline usage.

---

**Happy Renaming!** 🚀
