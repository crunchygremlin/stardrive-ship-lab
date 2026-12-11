#!/usr/bin/env python3
"""Make a design variant by swapping modules of the same footprint, under a new name.

Swapping in place keeps the slot geometry and the conduit network that was verified for the
base design, so a variant differs only in the part that changed.

    python3 variant.py "AI P1 Anvil" "AI P3 Anvil" "PhasorTurret2x2=FusionTurret2x2"
"""
import os
import sys

ROOT = os.environ.get('STARDRIVE_ROOT', '/mnt/fire/StarDrive')
DIR = os.path.join(ROOT, 'game/Content/ShipDesigns/Prototypes')


def find(name):
    path = os.path.join(DIR, name + '.design')
    if not os.path.exists(path):
        raise SystemExit(f'no design at {path}')
    return path


def sizes():
    out = {}
    for line in open(os.path.join(ROOT, 'combat-data/catalog.txt')):
        if line.startswith('MODULE|'):
            p = line.rstrip('\n').split('|')
            out[p[1]] = p[4]
    return out


def main():
    base, new, *swaps = sys.argv[1:]
    text = open(find(base)).read()
    known = sizes()
    for swap in swaps:
        old, fresh = swap.split('=')
        if old not in known or fresh not in known:
            raise SystemExit(f'unknown module in {swap!r}')
        if known[old] != known[fresh]:
            raise SystemExit(f'{old} is {known[old]} but {fresh} is {known[fresh]}')
        if old not in text:
            raise SystemExit(f'{old} is not in {base}')
        text = text.replace(old, fresh)

    text = text.replace('Name=' + base, 'Name=' + new)
    out = os.path.join(DIR, new + '.design')
    open(out, 'w').write(text)
    print(out)


if __name__ == '__main__':
    main()
