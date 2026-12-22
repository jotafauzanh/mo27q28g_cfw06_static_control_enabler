"""Unlock OLED Care > Static Control. UNOFFICIAL. MO27Q28G ONLY.
F06: reported working by one owner. F08: not tested on hardware.
Usage: python tools/patch.py F06
       python tools/patch.py F08 --experimental
Checks the stock image hash, changes one byte, writes a flashable copy to build/."""
import hashlib, os, shutil, sys
import paths

# version: (stock sha256, offset of "mov r7,#1 ; ret", bytes there)
PATCH = {
    'F06': ('8ecc5a1e41f018de3d9847201aad7acd1b059f33a6d9956e9bcc51a5a13e1250', 0x29A97),
    'F08': ('1d874aeb52e517c4a1ad93080de82c3a60bf6654a9ad7792b750e3939e1972cb', 0x29E0E),
}
def patched(ver, data):
    sha, off = PATCH[ver]
    if hashlib.sha256(data).hexdigest() != sha: raise ValueError('not the known stock %s image' % ver)
    if data[off:off+3] != b'\x7f\x01\x22': raise ValueError('unexpected bytes at 0x%X' % off)
    out = bytearray(data); out[off+1] = 0
    return bytes(out)

if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] not in PATCH: sys.exit(__doc__)
    ver = sys.argv[1]
    if ver == 'F08' and '--experimental' not in sys.argv:
        sys.exit('F08: only the menu lock was simulated. Add --experimental to continue.')
    src = os.path.join(paths.FW, ver, 'FWUPD'); dst = os.path.join(paths.ROOT, 'build', ver + '_unlocked')
    new = patched(ver, open(os.path.join(src, ver + '.bin'), 'rb').read())
    shutil.copytree(src, dst, dirs_exist_ok=True)
    open(os.path.join(dst, ver + '.bin'), 'wb').write(new)
    print('wrote', dst, '\nsha256', hashlib.sha256(new).hexdigest())
