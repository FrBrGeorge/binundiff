"""
binundiff.compare
~~~~~~~~~~~~~~~~

This module provides the core BinaryComparator class for comparing large
binary files using a chunk-skipping algorithm.
"""

import os
import binascii
from enum import Enum
from typing import Generator, Optional, List

class OutputFormat(Enum):
    """Supported output formats for differences."""
    SUMMARY = "summary"
    HEX = "hex"
    DIFF = "diff"

class BlockType(Enum):
    """Types of blocks identified during comparison."""
    MATCH = "MATCH"
    MISMATCH = "MISMATCH"

class BinaryComparator:
    """
    A class to compare two large binary files efficiently.

    Uses a block-skipping algorithm: it reads files in chunks (block_size).
    If chunks are identical, it continues. When a mismatch is found, 
    it records the start and end of the mismatching region.

    Attributes:
        path1 (str): Path to the first file.
        path2 (str): Path to the second file.
        block_size (int): Size of chunks to read and compare.
        mode (str): Reporting filter ('unmatched', 'matched', 'both').
        output_format (str): Visual format of the output ('summary', 'hex', 'diff').
        max_print_size (int): Maximum bytes to print for mismatch details (-1 for unlimited).
    """

    def __init__(
        self, 
        path1: str, 
        path2: str, 
        block_size: int = 1024, 
        mode: str = "unmatched",
        output_format: str = "summary",
        max_print_size: int = 256
    ):
        self.path1 = path1
        self.path2 = path2
        self.block_size = max(1, block_size)
        self.mode = mode
        self.output_format = output_format
        self.max_print_size = max_print_size
        self.file_size1 = os.path.getsize(path1)
        self.file_size2 = os.path.getsize(path2)
        self.max_size = max(self.file_size1, self.file_size2)

    def _format_hex(self, data: bytes, offset: int) -> str:
        """Formats a byte string into a hex dump line."""
        hex_str = binascii.hexlify(data).decode('utf-8')
        formatted = " ".join(hex_str[i:i+2] for i in range(0, len(hex_str), 2))
        ascii_str = "".join(chr(b) if 32 <= b <= 126 else "." for b in data)
        return f"{offset:08x}: {formatted:<48} |{ascii_str}|"

    def compare(self) -> Generator[str, None, None]:
        """
        Compares the two files and yields strings describing the differences.
        """
        with open(self.path1, 'rb') as f1, open(self.path2, 'rb') as f2:
            offset = 0
            current_block_type: Optional[BlockType] = None
            block_start = 0
            
            yield f"Comparing: {self.path1} ({self.file_size1} bytes)"
            yield f"      and: {self.path2} ({self.file_size2} bytes)"
            yield f"Block size: {self.block_size} bytes"
            yield "-" * 60

            while offset < self.max_size:
                chunk1 = f1.read(self.block_size)
                chunk2 = f2.read(self.block_size)
                
                is_match = (chunk1 == chunk2)
                block_type = BlockType.MATCH if is_match else BlockType.MISMATCH
                
                # Check if block type changed or if we just started
                if current_block_type is None:
                    current_block_type = block_type
                    block_start = offset
                elif block_type != current_block_type:
                    # Report previous block
                    report = self._report_block(current_block_type, block_start, offset, f1, f2)
                    if report:
                        yield report
                    
                    current_block_type = block_type
                    block_start = offset
                
                offset += len(chunk1) if len(chunk1) > 0 else len(chunk2)
                
                # Safety break for empty reads
                if not chunk1 and not chunk2:
                    break

            # Report the final block
            if current_block_type is not None:
                report = self._report_block(current_block_type, block_start, offset, f1, f2)
                if report:
                    yield report

    def _report_block(self, btype: BlockType, start: int, end: int, f1, f2) -> Optional[str]:
        """Handles the reporting logic for a single continuous block of match/mismatch."""
        size = end - start
        
        # Filter based on mode
        if self.mode == "unmatched" and btype == BlockType.MATCH:
            return None
        if self.mode == "matched" and btype == BlockType.MISMATCH:
            return None
            
        status = "OK" if btype == BlockType.MATCH else "DIFF"
        summary = f"[{status}] Offset: 0x{start:08x} - 0x{end:08x} | Size: {size} bytes"
        
        if self.output_format == "summary":
            return summary
            
        if btype == BlockType.MISMATCH:
            details = [summary]
            if self.output_format in ["hex", "diff"]:
                # Seek back to read the actual data for hex/diff
                # We save and restore positions to avoid messing up the main loop
                pos1 = f1.tell()
                pos2 = f2.tell()
                
                f1.seek(start)
                f2.seek(start)
                
                # Only dump a portion if limited
                if self.max_print_size == -1:
                    items_to_read = size
                else:
                    items_to_read = min(size, self.max_print_size)
                
                data1 = f1.read(items_to_read)
                data2 = f2.read(items_to_read)
                
                if self.output_format == "hex":
                    details.append("File 1:")
                    details.append(self._format_hex(data1, start))
                    details.append("File 2:")
                    details.append(self._format_hex(data2, start))
                elif self.output_format == "diff":
                    # Simple XOR or side-by-side diff
                    details.append(f"{'Offset':<10} | {'File 1':<8} | {'File 2':<8}")
                    for i in range(len(data1)):
                        b1 = data1[i]
                        b2 = data2[i] if i < len(data2) else None
                        if b1 != b2:
                            details.append(f"0x{start+i:08x} | 0x{b1:02x}     | 0x{b2:02x if b2 is not None else '--':<2}")
                            
                f1.seek(pos1)
                f2.seek(pos2)
                return "\n".join(details)
        
        return summary
