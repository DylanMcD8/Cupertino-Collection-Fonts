"""Rebuild the interactive study from the original paired outlines."""
from pathlib import Path

root = Path(__file__).resolve().parents[1]

def build_mixer():
    (root / 'index.html').write_text((root / 'Source' / 'panel.html').read_text())

if __name__ == '__main__':
    build_mixer()
