import tempfile
from pathlib import Path
from binundiff import BinaryComparator

def example_usage():
    # Create two temporary files with some differences
    with tempfile.NamedTemporaryFile(delete=False) as f1, \
         tempfile.NamedTemporaryFile(delete=False) as f2:
        
        # Identical header
        header = b"\x7fELF" + b"\x00" * 60
        f1.write(header)
        f2.write(header)
        
        # Mismatching body
        f1.write(b"CODE_A" * 10)
        f2.write(b"CODE_B" * 10)
        
        # Identical footer
        f1.write(b"END" * 5)
        f2.write(b"END" * 5)
        
        path1 = Path(f1.name)
        path2 = Path(f2.name)

    try:
        print(f"Comparing {path1} and {path2}...")
        
        # Use the API directly
        comparator = BinaryComparator(path1, path2, block_size=16)
        
        for line in comparator.compare():
            print(line)
            
    finally:
        # Cleanup
        path1.unlink(missing_ok=True)
        path2.unlink(missing_ok=True)

if __name__ == "__main__":
    example_usage()
