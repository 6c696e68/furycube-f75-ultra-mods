#!/usr/bin/env python3
"""Offline checks of the modded image in the 8051 emulator. Never talks to the keyboard."""
import os, random, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
FW = os.path.join(HERE, '..', 'firmware')
ORIG = os.path.join(FW, 'goc-f75-ultra.bin')
MOD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(FW, 'mod-caps-f75-ultra.bin')
TMP = tempfile.mkdtemp()
SIM = os.path.join(TMP, 'sim')
subprocess.run(['cc', '-O2', '-w', '-o', SIM, os.path.join(HERE, 'sim.c')], check=True)

orig = open(ORIG, 'rb').read()
at = lambda l, r, c: 0xCC00 + l * 256 + (c * 6 + r) * 2
code = lambda r, c: orig[at(0, r, c)] << 8 | orig[at(0, r, c) + 1]
pos = {code(r, c): (r, c) for r in range(6) for c in range(15) if code(r, c)}
CAPS = pos[0x39]
H, J, K, L, Y, P, U, O, BKSP, A, SHIFT, FN = (pos[x] for x in (0x0B, 0x0D, 0x0E, 0x0F, 0x1C, 0x13, 0x18, 0x12, 0x2A, 0x04, 0xE1, 0x5221))
dn = lambda t, k: (t, *k, '+')
up = lambda t, k: (t, *k, '-')
IDLE = (0, ())


def run(img, ev, scan=3000, nest=1, mode=0):
    """Returns [(ms, modifiers, keys)], emulator error byte, scan-stopped flag."""
    out = subprocess.run([SIM, img, str(scan), '5000', str(nest), str(mode)] + ['%d:%d,%d%s' % e for e in ev],
                         capture_output=True, text=True, timeout=100).stdout
    seq = []
    for m in re.finditer(r'(\d+) ms mod=(\w+) n=\d+ keys=([0-9A-F ]+)\|', out):
        s = (int(m[2], 16), tuple(k for k in m[3].split() if k != '00'))
        if not seq or seq[-1][1:] != s:
            seq.append((int(m[1]), *s))
    e = re.search(r'end891=(\d) end bad=(\w+).*2B=(\w+)', out)
    return seq, e[2], int(e[3], 16) & 4, int(e[1])


states = lambda seq: [x[1:] for x in seq]
key = lambda k, mod=0: (mod, (k,))
fails = 0


def check(name, good, info=''):
    global fails
    fails += not good
    print('PASS' if good else 'FAIL', name, '' if good else info)


def caps_cases(tag, **kw):
    def expect(name, ev, *want):
        got = states(run(MOD, ev, **kw)[0])
        check(tag + name, got == [IDLE, *want], got)
    expect('tap', [dn(20, CAPS), up(80, CAPS)], key('39'), IDLE)
    expect('hold 260 ms sends nothing', [dn(20, CAPS), up(280, CAPS)])
    for n, k, m, c in [('H', H, 0, '50'), ('J', J, 0, '51'), ('K', K, 0, '52'), ('L', L, 0, '4F'), ('Y', Y, 0, '4B'),
                       ('P', P, 0, '4E'), ('U', U, 4, '50'), ('O', O, 4, '4F'), ('Backspace', BKSP, 0, '4C')]:
        expect('caps+' + n, [dn(20, CAPS), dn(60, k), up(100, k), up(120, CAPS)], key(c, m), IDLE)
    expect('caps released first', [dn(20, CAPS), dn(60, H), up(90, CAPS), up(130, H)], key('50'), IDLE)
    expect('fast roll caps then A', [dn(20, CAPS), dn(50, A), up(80, CAPS), up(110, A)], key('04'), IDLE)
    expect('double tap', [dn(20, CAPS), up(50, CAPS), dn(80, CAPS), up(110, CAPS)], key('39'), IDLE, key('39'), IDLE)


def scenario(seed, keys, n=60, gaps=None):
    R, t, held, ev = random.Random(seed), 40, [], []
    for _ in range(n):
        t += R.choice(gaps) if gaps else R.randint(9, 40)
        k = R.choice(keys)
        if k in held or len(held) > 4:
            k = k if k in held else R.choice(held)
            held.remove(k); ev.append(up(t, k))
        else:
            held.append(k); ev.append(dn(t, k))
    for k in held:
        t += 12; ev.append(up(t, k))
    return ev


for scan in (600, 3000, 9000):
    for nest in (0, 1):
        caps_cases('scan=%d nest=%d ' % (scan, nest), scan=scan, nest=nest)
for mode in (1, 2, 3, 4):
    caps_cases('wireless mode %d ' % mode, mode=mode)
s = states(run(MOD, [dn(50, CAPS), dn(80, SHIFT), dn(110, H), up(140, H), up(170, SHIFT), up(200, CAPS)])[0])
check('caps+shift+H keeps shift', s == [IDLE, (2, ()), (2, ('50',)), (2, ()), IDLE], s)

# modifier+key codes written to an ordinary key: Shift+A, Ctrl+Alt+Gui+A, right Shift+A
for value, mod in [(0x0204, 0x02), (0x0D04, 0x0D), (0x1204, 0x20)]:
    img = bytearray(open(MOD, 'rb').read()); img[at(0, *J):at(0, *J) + 2] = value.to_bytes(2, 'big')
    f = os.path.join(TMP, '%04X.bin' % value); open(f, 'wb').write(img)
    s = states(run(f, [dn(50, J), up(90, J)])[0]); check('combo code %04X' % value, s == [IDLE, key('04', mod), IDLE], s)
img = bytearray(open(MOD, 'rb').read()); img[at(0, *J):at(0, *J) + 2] = b'\x43\x0D'  # LT(3,J) on another key
f = os.path.join(TMP, 'lt.bin'); open(f, 'wb').write(img)
s = states(run(f, [dn(50, J), up(90, J), dn(300, J), dn(350, H), up(380, H), up(400, J)])[0])
check('LT(3,x) on another key', s == [IDLE, key('0D'), IDLE, key('50'), IDLE], s)

plain = [(r, c) for r in range(6) for c in range(15) if (r, c) not in (CAPS, FN)]


def same(seed):
    ev = scenario(seed, plain); a, b = run(ORIG, ev), run(MOD, ev)
    return states(a[0]) == states(b[0]) and a[1] == b[1] == '00', len(a[0])


def released(seed):
    ks = [CAPS] * 6 + [H, J, L, U, O, SHIFT, BKSP] + [FN, A]
    q, bad, stopped, layer = run(MOD, scenario(seed, ks, 50, [9, 12, 25, 60, 150, 260]), scan=(800, 3000, 9000)[seed % 3], nest=seed >> 1 & 1)
    return states(q)[-1] == IDLE and bad == '00' and not stopped and not layer


with ThreadPoolExecutor(6) as ex:
    e, r = list(ex.map(same, range(120))), list(ex.map(released, range(200)))
check('other keys behave as the original in 120 random runs (%d reports)' % sum(x[1] for x in e), all(x[0] for x in e), [i for i, x in enumerate(e) if not x[0]])
check('no key or layer stuck in 200 random Caps runs', all(r), [i for i, x in enumerate(r) if not x])
print('ALL OK' if not fails else '%d FAILED' % fails)
sys.exit(bool(fails))
