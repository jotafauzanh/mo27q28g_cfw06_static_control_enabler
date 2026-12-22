"""Extract a Gigabyte 7-Zip self-extracting updater WITHOUT running it.
Usage: python tools/unpack.py path/to/MO27Q28G_F06_20251103.exe F06   (or ... F08)"""
import io, os, re, sys
import py7zr, paths

if len(sys.argv) != 3: sys.exit(__doc__)
data = open(sys.argv[1], 'rb').read()
out = os.path.join(paths.FW, sys.argv[2])
for m in re.finditer(re.escape(b"7z\xbc\xaf\x27\x1c"), data):
    try: z = py7zr.SevenZipFile(io.BytesIO(data[m.start():]))
    except Exception: continue      # signature bytes inside the SFX stub
    z.extractall(out); print('extracted to', out); break
else:
    sys.exit('no 7z archive found')
