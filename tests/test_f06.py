"""Run real F06 code in the emulator. Panel I2C, delays, timers and HDR state are stubbed."""
import os, random
import pytest, paths
from emu import M
from patch import patched
if not os.path.exists(paths.F06): pytest.skip('F06.bin not extracted', allow_module_level=True)
ORG = open(paths.F06, 'rb').read(); NEW = patched('F06', ORG)

def setup(im, hdr=0, mode=3):
    m = M(im); m.panel = {i: 0 for i in range(0x1000)}; m.panel[1] = 0xE0; m.w = []; m.saved = []
    ptr = lambda s: s.r(2) << 8 | s.r(1); reg = lambda s: s.r(6) << 8 | s.r(7)
    def rd(s):
        for i in range(s.r(5)): s.x[ptr(s)+i] = s.panel[reg(s)+i]
        s.wc(1)
    def wr(s):
        v = [s.x[ptr(s)+i] for i in range(s.r(5))]
        for i, q in enumerate(v): s.panel[reg(s)+i] = q
        s.w.append((reg(s), v)); s.wc(1)
    m.hooks.update({(12, 0xfe17): rd, (12, 0xfcd1): wr, (4, 0xfaf5): lambda s: None, (4, 0xcb1b): lambda s: None,
                    (20, 0xf916): lambda s: s.wc(hdr), (7, 0xfa42): lambda s: s.wr(7, mode),
                    (10, 0xbf71): lambda s: None, (10, 0xfd58): lambda s: s.saved.append(s.x[0xd83c])})
    m.x[0xd629] = 0x77; m.x[0xd83c] = 0x10
    return m
STATES = [(0, 3)] + [(1, i) for i in range(5)]

@pytest.mark.parametrize('hdr,mode', STATES)
def test_static_control_lock(hdr, mode):
    assert setup(ORG, hdr, mode).call(2, 0x95aa, r7=0xa9) == 1     # stock: always greyed out
    assert setup(NEW, hdr, mode).call(2, 0x95aa, r7=0xa9) == 0

def test_patch_changes_only_static_control():
    random.seed(1)
    for t in range(6):
        ram = bytes(random.choice((0, 0, 1, 2, 3, random.randrange(256))) for _ in range(65536))
        for it in range(256):
            r = []
            for im in (ORG, NEW):
                m = setup(im, t & 1, t % 5); m.x[:] = ram; r.append(m.call(2, 0x95aa, limit=20000, r7=it))
            assert (r[0] != r[1]) == (it == 0xa9)

@pytest.mark.parametrize('hdr', [0, 1])
@pytest.mark.parametrize('value,setting,reg', [(1, 0x76, 0xA0), (0, 0x77, 0xE0)])   # 1 = Off, 0 = On
def test_menu_choice_reaches_panel(hdr, value, setting, reg):
    m = setup(NEW, hdr); m.x[0xd743] = value; m.x[0xd629] = 0x76 if value == 0 else 0x77
    m.call(13, 0xd4fe, r7=0xa9)
    assert m.x[0xd629] == setting and m.w == [(1, [reg])]

@pytest.mark.parametrize('on,gate,reg', [(0, 0, 0xA0), (1, 0x10, 0xE0)])
def test_stock_factory_tpc_switch(on, gate, reg):
    m = setup(ORG); m.x[0xd727] = on; m.x[0xd83c] = 0 if on else 0x10
    m.call(10, 0xf994)
    assert m.x[0xd83c] == gate and m.saved == [gate] and m.w == [(1, [reg])]

def test_tpc_off_overrides_static_control_at_power_on():
    m = setup(ORG); m.x[0xd83c] = 0; m.call(18, 0xfcdc)
    assert m.w == [(1, [0xA0])]

@pytest.mark.parametrize('key', [0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80])
def test_factory_flag_key(key):
    m = setup(ORG); m.x[0xe595] = 0                                # power state 0
    m.hooks[(20, 0xeab6)] = m.hooks[(11, 0xfea5)] = lambda s: None
    m.call(23, 0x82ca, r7=key)
    assert m.x[0xd810] == (0x03 if key == 0x20 else 0)
