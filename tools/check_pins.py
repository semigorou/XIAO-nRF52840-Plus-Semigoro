"""Compare DTS GPIO assignments to the exported Rev O 3x6 PCB connection table."""
import csv
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
shield = root / 'config/boards/shields/charybdis'
rows = list(csv.DictReader((root / 'docs/wiring.csv').open(encoding='utf-8-sig')))

def gpio(side, net):
    found = [r['nrf_gpio'] for r in rows if r['side'] == side and r['carrier_net'] == net]
    assert len(found) == 1, (side, net, found)
    m = re.fullmatch(r'P([01])\.(\d+)', found[0])
    assert m, (side, net)
    return tuple(map(int, m.groups()))

def property_gpios(text, prop):
    match = re.search(r'\b' + re.escape(prop) + r'\s*=([^;]+);', text)
    assert match, prop
    return [tuple(map(int, pair)) for pair in re.findall(r'&gpio([01])\s+(\d+)', match[1])]

common = (shield / 'charybdis.dtsi').read_text()
for side, name in [('L', 'left'), ('R', 'right')]:
    overlay = (shield / f'charybdis_{name}.overlay').read_text()
    suffix = side.lower()
    actual_rows = property_gpios(common, 'row-gpios')
    actual_cols = property_gpios(overlay, 'col-gpios')
    assert actual_rows == [gpio(side, f'row{i}_{suffix}') for i in range(1, 5)]
    assert actual_cols == [gpio(side, f'col{i}_{suffix}') for i in range(1, 7)]
    assert len(set(actual_rows + actual_cols)) == 10
    assert (0, 13) not in actual_rows + actual_cols
    if side == 'R':
        assert property_gpios(overlay, 'cs-gpios') == [gpio(side, 'rgb_l')]
        assert property_gpios(overlay, 'irq-gpios') == [gpio(side, 'miso_r')]
        for signal, net in [('SCK', 'sc_r'), ('MOSI', 'mosi_r'), ('MISO', 'mosi_r')]:
            actual = [tuple(map(int, pair)) for pair in re.findall(
                r'NRF_PSEL\(SPIM_' + signal + r',\s*(\d+),\s*(\d+)\)', overlay)]
            assert len(actual) == 2 and all(p == gpio(side, net) for p in actual)
    else:
        five_way = overlay.split('five_way: five_way', 1)[1].split('};', 1)[0]
        expected = [gpio('L', n) for n in ['miso_l','sc_l','SPARE_D13_L','SPARE_D17_L','SPARE_D18_L']]
        assert property_gpios(five_way, 'input-gpios') == expected
        assert len(set(actual_rows+actual_cols+expected)) == 15
        assert 'row-offset = <4>' in overlay
        assert 'zmk,kscan-composite' in overlay
        assert 'alps,ec11' not in common

assert 'diode-direction = "row2col"' in common
assert 'CONFIG_ZMK_EXT_POWER=y' not in '\n'.join(p.read_text() for p in (root / 'config').rglob('*.conf'))
assert 'gpio_pin_configure(port, 13, GPIO_INPUT)' in (root / 'src/charge.c').read_text()
assert 'BOARD_SEEEDUINO_XIAO_BLE' in (root / 'Kconfig').read_text()
import json
layout = json.loads((root/'config/charybdis.json').read_text())['layouts']['default_transform']['layout']
positions = [tuple(map(int, p)) for p in re.findall(r'RC\((\d+),\s*(\d+)\)',common)]
assert len(positions)==49 and len(set(positions))==49
assert [(p['row'],p['col']) for p in layout] == positions
keymap=(root/'config/charybdis.keymap').read_text()
for bindings in re.findall(r'(?<![\w-])bindings\s*=\s*<([^>]+)>', keymap):
    assert len(re.findall(r'&\w+',bindings))==49
assert len(re.findall(r'layer_\d+\s*\{',keymap))==4
assert 'sensor-bindings' not in keymap
print('PASS: Rev O GPIO, 49-key matrix transform, five-way, PMW3610 and charge selector')
