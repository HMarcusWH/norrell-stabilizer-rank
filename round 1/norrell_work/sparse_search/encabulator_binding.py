"""Pinned, relocatable import of the exact rational Encabulator engine."""
from pathlib import Path
import hashlib
import os
import sys

TASK_ROOT = Path(__file__).resolve().parents[2]
REPO = Path(os.environ.get('ENCABULATOR_ROOT', str(TASK_ROOT/'vendor/encabulator')))
REVISION = 'f8169b150b069919f16097961994059162c61d1e'
DISCOVER_SHA256 = '163c05ac8d31b93261c0d9a2c884bd989cb9e1061d59d590e65302efd8429399'
SOURCE = REPO/'companions/discovery/discover.py'
if not SOURCE.is_file():
    raise RuntimeError('Set ENCABULATOR_ROOT to the pinned Encabulator source checkout, or place it at taskroot/vendor/encabulator.')
if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != DISCOVER_SHA256:
    raise RuntimeError('Encabulator discover.py does not match the pinned research dependency.')
sys.path.insert(0,str(SOURCE.parent))
from discover import ObservationFactor, Span, Work

def provenance():
    return {'encabulator_revision': REVISION, 'encabulator_discover_sha256': DISCOVER_SHA256}
