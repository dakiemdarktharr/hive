"""Publish the numerical subset of a completed, hosted SciFact audit."""
import argparse
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET
import zipfile


FILES = ('oracle-summary.json', 'pruning-transitions.json', 'parity.json',
         'pruning-before-parity.json', 'official-source.json')


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def publish(extracted, raw_archive, destination, stem):
    extracted, raw_archive, destination = map(Path, (extracted, raw_archive, destination))
    audit, contracts = extracted / 'audit', extracted / 'contracts'
    summary = json.loads((audit / 'oracle-summary.json').read_text(encoding='utf-8'))
    parity = json.loads((audit / 'parity.json').read_text(encoding='utf-8'))
    before = json.loads((audit / 'pruning-before-parity.json').read_text(encoding='utf-8'))
    transition = json.loads((audit / 'pruning-transitions.json').read_text(encoding='utf-8'))
    ready = json.loads((contracts / 'manifest.json').read_text(encoding='utf-8'))
    if (ready.get('status') != 'passed' or ready['source'] != summary['source'] or
            summary['inference_rerun'] or summary['tasks'] != 32 or
            summary['native_metric_comparisons'] != 1188 or
            summary['pre_pruning_metric_comparisons'] != 12 or
            summary['native_mismatches'] or parity['mismatches'] or before['mismatches'] or
            transition['pre_pruning_native_mismatches'] or
            transition['capture_freeze_hash'] != summary['capture_freeze_hash']):
        raise ValueError('incomplete or inconsistent six-arm hosted audit')
    destination.mkdir(parents=True, exist_ok=True)
    archive = destination / (stem + '-numerical.zip')
    receipt_path = destination / (stem + '-receipt.json')
    if archive.exists() or receipt_path.exists():
        raise FileExistsError('refusing to replace a published audit')
    entries = {name: (audit / name).read_bytes() for name in FILES}
    entries['contracts/manifest.json'] = (contracts / 'manifest.json').read_bytes()
    entries['README.txt'] = ("Numerical subset of a private hosted scorer audit. Gold rows, "
                             "claim text and source abstracts remain in the private archive. "
                             "The gold-guided oracle is offline only.\n").encode()
    with zipfile.ZipFile(archive, 'x', compression=zipfile.ZIP_DEFLATED) as bundle:
        for name, data in sorted(entries.items()):
            info = zipfile.ZipInfo(name, date_time=(2026, 11, 28, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            bundle.writestr(info, data)
    xml = ET.fromstring((contracts / 'tests.xml').read_text(encoding='utf-8'))
    receipt = {'source': summary['source'], 'capture_source': summary['capture_source'],
               'capture_freeze_hash': summary['capture_freeze_hash'],
               'input_package_ref': summary['input_package_ref'],
               'input_package_sha256': summary['input_package_sha256'],
               'raw_private_bytes': raw_archive.stat().st_size,
               'raw_private_sha256': sha256(raw_archive),
               'public_numerical_bytes': archive.stat().st_size,
               'public_numerical_sha256': sha256(archive),
               'official_metric_comparisons': summary['native_metric_comparisons'],
               'official_metric_mismatches': parity['mismatches'],
               'pre_pruning_metric_comparisons': before['compared_metrics'],
               'pre_pruning_metric_mismatches': before['mismatches'],
               'tests': [element.attrib for element in xml.iter('testsuite')],
               'scope': 'hosted, evaluator-only development audit; no new inference or proposed policy'}
    receipt_path.write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
    return receipt


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--extracted', required=True)
    parser.add_argument('--raw-archive', required=True)
    parser.add_argument('--destination', required=True)
    parser.add_argument('--stem', required=True)
    args = parser.parse_args()
    print(json.dumps(publish(args.extracted, args.raw_archive, args.destination, args.stem), indent=2))
