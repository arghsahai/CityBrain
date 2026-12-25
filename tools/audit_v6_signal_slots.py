"""Offline sensitivity check for empty signal slots in the retained V6 network."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

import sumolib

from citybrain.v6.corridor import NET, NETWORK, TLS
from tools.audit_v6_movements import JUNCTION, check

OSM = '3276d00790a4f4674ccc4b744da7260132be865a955a699106ce429ec3e36225'
TYPES = '90435cb5ab03c71de7822841fad52481743fbd35af3142a2c87230c9f2fd39b6'
APPROACH = '-828342699'


def mapping(path):
    xml = ET.parse(path)
    links = xml.findall(f'connection[@tl="{JUNCTION}"]')
    phases = xml.findall(f'tlLogic[@id="{JUNCTION}"]/phase')
    slots = {}
    for link in links:
        index = link.attrib['linkIndex']
        check(index not in slots, 'Unexpected shared slot')
        slots[index] = {k: link.attrib[k] for k in ('from', 'fromLane', 'to', 'toLane', 'via')}
    return dict(slots=slots, phases=[dict(state=p.attrib['state'], seconds=float(p.attrib['duration']))
                                     for p in phases])


def pedestrian_scope():
    net = sumolib.net.readNet(str(NET), withInternal=True)
    xml = ET.parse(NET)
    allowed = {}
    for key in (JUNCTION, TLS):
        links = net.getNode(key).getConnections()
        allowed[key] = sorted(link.getTLLinkIndex() for link in links
                              if link.getTLSID() == key and link.allows('pedestrian'))
    return dict(allowed_slots=allowed, crossing_edges=len(xml.findall('edge[@function="crossing"]')),
                walking_areas=len(xml.findall('edge[@function="walkingarea"]')))


def audit():
    source = NET.with_name('chennai.osm.xml')
    types = NET.with_name('osmNetconvert.typ.xml')
    for path, expected in ((NET, NETWORK), (source, OSM), (types, TYPES)):
        check(sha256(path.read_bytes()).hexdigest() == expected, 'Unreviewed map input')
    binary = sumolib.checkBinary('netconvert')
    version = subprocess.check_output([binary, '--version'], text=True).splitlines()[0]
    check(version == 'Eclipse SUMO netconvert 1.27.1', 'Unreviewed network converter')

    def convert(output, *args):
        subprocess.run([binary, *args, '--output-file', output, '--no-turnarounds',
                        '--xml-validation', 'never'], check=True, capture_output=True)

    with TemporaryDirectory(prefix='v6-slots-') as root:
        raw, full, removed = [Path(root)/name for name in ('raw.xml', 'full.xml', 'removed.xml')]
        convert(raw, '--osm-files', source, '--type-files', types, '--geometry.remove',
                '--roundabouts.guess', '--ramps.guess', '--junctions.join',
                '--keep-edges.by-vclass', 'passenger,emergency', '--output.street-names', 'true')
        convert(full, '--sumo-net-file', raw, '--tls.set', f'{TLS},{JUNCTION}')
        convert(removed, '--sumo-net-file', full, '--remove-edges.explicit=' + APPROACH)
        original, reduced, pilot = map(mapping, (full, removed, NET))
        check(reduced == pilot, 'Single edge removal did not reproduce the pilot mapping')
        check(original['phases'] == pilot['phases'], 'Ordinary phase mismatch')
        check(set(original['slots']) == set('012345'), 'Unexpected untrimmed movements')
        missing = sorted(original['slots'].keys() - pilot['slots'].keys())
        check(missing == ['2', '3'] and all(original['slots'][s]['from'] == APPROACH for s in missing),
              'Unexplained slot gap')
        for slot, link in pilot['slots'].items():
            # SUMO renumbers internal lanes when an approach is removed.
            check(all(original['slots'][slot][k] == v for k, v in link.items() if k != 'via'),
                  'Surviving lane pair changed')
        return dict(junction=JUNCTION, version=version, network_sha256=NETWORK, osm_sha256=OSM,
                    typemap_sha256=TYPES, removed_approach=APPROACH, missing_slots=missing,
                    before=original, after_matching_pilot=reduced, pilot_pedestrians=pedestrian_scope())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    output = parser.parse_args().output
    result = audit()
    with output.open('x') as handle:
        json.dump(result, handle, indent=2, sort_keys=True)
        handle.write('\n')
