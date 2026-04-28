import argparse
import sys
from pathlib import Path
from binundiff.compare import BinaryComparator, OutputFormat

def main():
    parser = argparse.ArgumentParser(
        description="Compare two binary files and locate unmatched blocks."
    )
    parser.add_argument("file1", help="First binary file to compare")
    parser.add_argument("file2", help="Second binary file to compare")
    parser.add_argument(
        "-b", "--block-size", 
        type=int, 
        default=1024, 
        help="Minimum block size for skipping equal blocks (default: 1024 bytes)"
    )
    parser.add_argument(
        "-m", "--mode",
        choices=["unmatched", "matched", "both"],
        default="unmatched",
        help="Reporting mode: show unmatching, matching, or both types of blocks"
    )
    parser.add_argument(
        "-f", "--format",
        choices=["summary", "hex", "diff"],
        default="summary",
        help="Output format (default: summary)"
    )
    parser.add_argument(
        "-p", "--max-print-size",
        type=int,
        default=256,
        help="Maximum bytes to print for differences (-1 for unlimited, default: 256)"
    )
    parser.add_argument(
        "-w", "--width",
        type=int,
        default=80,
        help="Screen width for output formatting (default: 80)"
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable verbose output"
    )

    args = parser.parse_args()

    f1 = Path(args.file1)
    f2 = Path(args.file2)

    if not f1.exists():
        print(f"Error: {f1} does not exist.")
        sys.exit(1)
    if not f2.exists():
        print(f"Error: {f2} does not exist.")
        sys.exit(1)

    comparator = BinaryComparator(
        f1, 
        f2, 
        block_size=args.block_size,
        mode=args.mode,
        output_format=args.format,
        max_print_size=args.max_print_size,
        width=args.width
    )

    try:
        for result in comparator.compare():
            print(result)
    except Exception as e:
        print(f"An error occurred during comparison: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
