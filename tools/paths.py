"""Shared paths. Firmware images are never committed; see README."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FW = os.path.join(ROOT, 'firmware')
F06 = os.path.join(FW, 'F06', 'FWUPD', 'F06.bin')
F08 = os.path.join(FW, 'F08', 'FWUPD', 'F08.bin')
LISTING = os.path.join(ROOT, 'listing')
