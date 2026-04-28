# binundiff

A pure Python utility for comparing large binary files. It efficiently locates unmatched blocks by skipping equal segments of a specified size (default 1KiB).

## Features
- **Efficient Comparison**: Streams files using generators to minimize memory usage, making it suitable for multi-gigabyte files.
- **Block Skipping**: Automatically skips identical blocks to focus on areas of interest.
- **Customizable**: Adjustable block sizes and reporting modes (matched, unmatched, or both).
- **Multiple Output Formats**:
  - `summary`: High-level overview of offsets and sizes.
  - `hex`: Hexadecimal dump of mismatched data.
  - `diff`: Byte-by-byte comparison of differences.
- **MIT Licensed**: Professional-grade open source.

## Installation

```bash
# Build the wheel
python3 -m build

# Install the package
pip install dist/binundiff-0.1.0-py3-none-any.whl
```

## Usage Example

### CLI
```bash
# Run as a script
binundiff file1.bin file2.bin --block-size 1024 --format hex

# Or via module execution
python3 -m binundiff file1.bin file2.bin
```

### Programmatic API
```python
from binundiff import BinaryComparator

comparator = BinaryComparator("file1.bin", "file2.bin", block_size=2048)
for result in comparator.compare():
    print(result)
```

## API
The `BinaryComparator` class provides a streaming generator `compare()` that yields formatted strings for each detected block.

## Development
To run tests:
```bash
python3 -m unittest discover tests
```
