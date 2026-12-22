import os
import pytest, paths
from emu import M
from patch import patched
if not os.path.exists(paths.F08): pytest.skip('F08.bin not extracted', allow_module_level=True)
ORG = open(paths.F08, 'rb').read(); NEW = patched('F08', ORG)
@pytest.mark.parametrize('hdr,mode', [(0, 3)] + [(1, i) for i in range(5)])
def test_static_control_lock(hdr, mode):
    for im, want in ((ORG, 1), (NEW, 0)):
        m = M(im); m.hooks[(7, 0xef91)] = lambda s: s.wc(hdr); m.hooks[(8, 0xf626)] = lambda s: s.wr(7, mode)
        assert m.call(2, 0x990d, r7=0xaa) == want
