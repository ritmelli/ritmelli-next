import sys
from pathlib import Path

for folder in Path(sys.argv[1]).parents:
    for test in sorted([*folder.glob("*_test.py"), *folder.glob("*_measure.py")]):
        print(test.as_posix())
