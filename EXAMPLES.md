# Usage Examples

This document provides detailed examples of using the Batch File Renaming Utility in various scenarios.

## Table of Contents
- [Basic Examples](#basic-examples)
- [Photography Workflows](#photography-workflows)
- [Development Projects](#development-projects)
- [Document Management](#document-management)
- [Advanced Patterns](#advanced-patterns)

## Basic Examples

### Example 1: Simple Sequential Numbering

**Scenario**: Rename vacation photos with sequential numbers

```bash
# Preview the changes
python batch_rename.py rename \
  --directory ~/Pictures/vacation2025 \
  --number \
  --prefix "vacation" \
  --start 1 \
  --padding 4 \
  --preview

# Output preview:
# IMG_1234.jpg → vacation_0001.jpg
# IMG_1235.jpg → vacation_0002.jpg
# IMG_1236.jpg → vacation_0003.jpg

# Apply the changes
python batch_rename.py rename \
  --directory ~/Pictures/vacation2025 \
  --number \
  --prefix "vacation" \
  --start 1 \
  --padding 4
```

### Example 2: Add Date Stamps

**Scenario**: Add modification date to document backups

```bash
python batch_rename.py rename \
  --directory ~/Documents/reports \
  --date \
  --prefix "report" \
  --date-format "%Y-%m-%d" \
  --extensions .pdf,.docx

# Output:
# quarterly.pdf → report_2025-11-09.pdf
# annual.docx → report_2025-11-09.docx
```

### Example 3: Lowercase All Filenames

**Scenario**: Standardize filenames to lowercase

```bash
python batch_rename.py rename \
  --directory ~/Downloads \
  --case lower

# Output:
# MyDocument.PDF → mydocument.pdf
# IMPORTANT_FILE.TXT → important_file.txt
```

## Photography Workflows

### Example 4: Organize Event Photos

**Scenario**: Wedding photos with date and sequence

```bash
# First, add date and event name
python batch_rename.py rename \
  --directory ~/Photos/wedding_smith \
  --template "2025-11-09_Smith_Wedding_{index1}" \
  --extensions .jpg,.raw

# Output:
# DSC_0001.jpg → 2025-11-09_Smith_Wedding_1.jpg
# DSC_0002.jpg → 2025-11-09_Smith_Wedding_2.jpg
# DSC_0003.raw → 2025-11-09_Smith_Wedding_3.raw
```

### Example 5: Batch Rename by Creation Date

**Scenario**: Rename photos using their creation (EXIF) date

```bash
python batch_rename.py rename \
  --directory ~/Photos/raw_imports \
  --date \
  --creation-date \
  --date-format "%Y%m%d_%H%M%S" \
  --prefix "IMG"

# Output (based on actual file creation times):
# photo1.jpg → IMG_20251109_143022.jpg
# photo2.jpg → IMG_20251109_143145.jpg
```

### Example 6: Rename with Photographer Watermark

**Scenario**: Add photographer name to all images

```bash
python batch_rename.py rename \
  --directory ~/Portfolio/2025 \
  --template "JohnDoe_Photography_{date}_{index1}" \
  --extensions .jpg

# Output:
# image1.jpg → JohnDoe_Photography_20251109_1.jpg
# portrait.jpg → JohnDoe_Photography_20251109_2.jpg
```

## Development Projects

### Example 7: Rename Test Files

**Scenario**: Standardize test file naming

```bash
python batch_rename.py rename \
  --directory ./tests \
  --regex "test-(.+)" \
  --replace "test_\1" \
  --extensions .py

# Output:
# test-utils.py → test_utils.py
# test-models.py → test_models.py
# test-views.py → test_views.py
```

### Example 8: Version Number in Filenames

**Scenario**: Add version numbers to release builds

```bash
python batch_rename.py rename \
  --directory ./dist \
  --template "myapp_v2.1.0_{name}" \
  --extensions .exe,.dmg,.deb

# Output:
# installer.exe → myapp_v2.1.0_installer.exe
# package.dmg → myapp_v2.1.0_package.dmg
```

### Example 9: Clean Up Download Prefixes

**Scenario**: Remove "Copy of", "download", etc. from filenames

```bash
python batch_rename.py rename \
  --directory ~/Downloads \
  --regex "^(Copy of |download_|tmp_|new_)" \
  --replace ""

# Output:
# Copy of document.pdf → document.pdf
# download_image.jpg → image.jpg
# tmp_data.csv → data.csv
```

## Document Management

### Example 10: Archive with Timestamps

**Scenario**: Create timestamped archive copies

```bash
python batch_rename.py rename \
  --directory ~/Archives/backups \
  --date \
  --date-format "%Y-%m-%d_%H%M" \
  --suffix "backup" \
  --extensions .zip,.tar.gz

# Output:
# database.zip → 2025-11-09_1430_backup.zip
# files.tar.gz → 2025-11-09_1430_backup.tar.gz
```

### Example 11: Client Document Organization

**Scenario**: Organize client documents with standardized naming

```bash
python batch_rename.py rename \
  --directory ~/Documents/Client_Projects/ACME_Corp \
  --template "ACME_{date}_{name}" \
  --preview

# Output:
# proposal.pdf → ACME_20251109_proposal.pdf
# contract.docx → ACME_20251109_contract.docx
# invoice.xlsx → ACME_20251109_invoice.xlsx
```

### Example 12: Replace Spaces with Underscores

**Scenario**: Make filenames command-line friendly

```bash
python batch_rename.py rename \
  --directory ~/Documents \
  --regex " " \
  --replace "_"

# Output:
# My Document.pdf → My_Document.pdf
# Project Plan 2025.docx → Project_Plan_2025.docx
```

## Advanced Patterns

### Example 13: Extract and Reformat Dates

**Scenario**: Reformat dates in existing filenames

```bash
# Convert from "file_2025_11_09" to "20251109_file"
python batch_rename.py rename \
  --directory ./data \
  --regex "(.+?)_(\d{4})_(\d{2})_(\d{2})" \
  --replace "\2\3\4_\1"

# Output:
# report_2025_11_09.csv → 20251109_report.csv
# data_2025_10_15.json → 20251015_data.json
```

### Example 14: Combine Multiple Renaming Operations

**Scenario**: First lowercase, then add numbering

```bash
# Step 1: Convert to lowercase
python batch_rename.py rename \
  --directory ~/Music/Album \
  --case lower

# Step 2: Add track numbers
python batch_rename.py rename \
  --directory ~/Music/Album \
  --template "{index1:02d}_{name}" \
  --extensions .mp3

# Result:
# Track One.MP3 → track one.mp3 → 01_track one.mp3
# Track Two.MP3 → track two.mp3 → 02_track two.mp3
```

### Example 15: Filter with Regex Pattern

**Scenario**: Only rename files matching a specific pattern

```bash
# Only rename files that start with "temp"
python batch_rename.py rename \
  --directory ~/Downloads \
  --filter "^temp.*" \
  --regex "temp_" \
  --replace "final_"

# Output (only files starting with "temp" are affected):
# temp_document.pdf → final_document.pdf
# temp_image.jpg → final_image.jpg
# other_file.txt → (unchanged)
```

### Example 16: Recursive Directory Processing

**Scenario**: Rename files in all subdirectories

```bash
python batch_rename.py rename \
  --directory ~/Projects \
  --recursive \
  --regex "\.bak$" \
  --replace ".backup" \
  --preview

# Output (searches all subdirectories):
# ~/Projects/app/file.txt.bak → file.txt.backup
# ~/Projects/app/data/config.json.bak → config.json.backup
# ~/Projects/docs/readme.md.bak → readme.md.backup
```

### Example 17: Complex Template with Multiple Placeholders

**Scenario**: Create descriptive filenames with multiple components

```bash
python batch_rename.py rename \
  --directory ~/Exports \
  --template "{parent}_{date}_{time}_{index1:04d}_{ext}"

# Output (with parent directory "reports"):
# data.csv → reports_20251109_143022_0001_csv.csv
# summary.json → reports_20251109_143022_0002_json.json
```

### Example 18: Undo Mistakes

**Scenario**: Oops! Made a mistake in renaming

```bash
# View what was renamed
python batch_rename.py undo --list

# Output:
# ID    Timestamp                 Files Renamed
# --------------------------------------------------
# 3     2025-11-09T14:30:22       15
# 2     2025-11-09T13:15:45       8
# 1     2025-11-09T12:00:10       23

# Undo the last operation
python batch_rename.py undo

# Or undo without confirmation
python batch_rename.py undo --yes
```

## Best Practices

### Always Preview First

```bash
# GOOD: Preview before executing
python batch_rename.py rename --directory ./files --number --preview
# Review output, then run without --preview

# AVOID: Running without preview
python batch_rename.py rename --directory ./files --number
```

### Test on Sample Files

```bash
# Create a test directory
mkdir -p ~/test_rename
cp ~/important_files/* ~/test_rename/

# Test rename operation
python batch_rename.py rename --directory ~/test_rename --number

# If satisfied, run on actual files
python batch_rename.py rename --directory ~/important_files --number
```

### Use Specific Extensions

```bash
# GOOD: Target specific file types
python batch_rename.py rename \
  --directory ./mixed \
  --extensions .jpg,.png \
  --number

# AVOID: Renaming all files when you only want images
python batch_rename.py rename --directory ./mixed --number
```

### Keep Undo History

```bash
# GOOD: Default behavior keeps history
python batch_rename.py rename --directory ./files --number

# AVOID: Disabling history (unless you're certain)
python batch_rename.py rename --directory ./files --number --no-history
```

## Troubleshooting Examples

### Handling Special Characters

```bash
# Remove special characters from filenames
python batch_rename.py rename \
  --directory ./files \
  --regex "[^a-zA-Z0-9._-]" \
  --replace "_"

# Output:
# file@#$.pdf → file___.pdf
# my&file!.txt → my_file_.txt
```

### Resolving Naming Conflicts

```bash
# If you get conflicts, add more unique elements
python batch_rename.py rename \
  --directory ./files \
  --template "{name}_{index1:03d}"

# This ensures each file gets a unique number even if names are similar
```

---

These examples cover common use cases. Combine different options to create custom workflows that fit your specific needs!
