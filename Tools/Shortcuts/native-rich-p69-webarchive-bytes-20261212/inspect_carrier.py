#!/usr/bin/env python3
"""Preserve and inspect one original native diagnostic carrier; never run a shortcut."""
import argparse
import base64
import collections
import hashlib
import json
import pathlib
import plistlib
from html.parser import HTMLParser

SCOPE = '283615b0-6031-4a7d-b555-bb2f9fc22b2c'
PREFIX = 'x-coredata://11A48086-856C-4A18-B4A9-75D50D0BC265/ICNote/'
EXPECTED = {
    PREFIX + 'p69': 'עשיר / Rich',
}
BINDING = 'verified fixed synthetic fixture; runtime metadata required'
MAX_CARRIER = 2 * 1024 * 1024
MAX_RECORD = 512 * 1024
MAX_TOTAL = 512 * 1024
KEYS = {'schemaVersion', 'scope', 'originalSourceID', 'sourceIDBinding',
        'title', 'captureFormat', 'rawBase64'}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def no_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate JSON key: ' + key)
        result[key] = value
    return result


class HTMLFacts(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags = collections.Counter()
        self.directions = collections.Counter()
        self.styles = []
        self.image_sources = []
        self.text = []

    def handle_starttag(self, tag, attrs):
        self.tags[tag] += 1
        values = dict(attrs)
        if values.get('dir'):
            self.directions[values['dir']] += 1
        if values.get('style'):
            self.styles.append(values['style'])
        if tag == 'img':
            self.image_sources.append(values.get('src'))

    def handle_data(self, data):
        self.text.append(data)


def write_new(path, data):
    with path.open('xb') as handle:
        handle.write(data)
    return {'path': str(path), 'bytes': len(data), 'sha256': sha(data)}


def inspect_archive(data, directory):
    archive = plistlib.loads(data)
    assert isinstance(archive, dict), 'WebArchive root must be a dictionary'
    main = archive.get('WebMainResource')
    assert isinstance(main, dict), 'WebMainResource missing'
    resources = []
    main_html = None
    total_resources = 0

    def visit(node, prefix, depth=0):
        nonlocal main_html, total_resources
        assert depth <= 8, 'Unexpected WebArchive nesting'
        assert isinstance(node, dict)
        main_resource = node.get('WebMainResource')
        assert isinstance(main_resource, dict)
        subresources = node.get('WebSubresources', [])
        subframes = node.get('WebSubframeArchives', [])
        assert isinstance(subresources, list) and isinstance(subframes, list)
        assert len(subresources) <= 1000 and len(subframes) <= 100
        for label, resource in [('main', main_resource)] + [
                ('resource-' + str(index).zfill(3), resource)
                for index, resource in enumerate(subresources)]:
            assert isinstance(resource, dict)
            content = resource.get('WebResourceData')
            assert isinstance(content, bytes), 'Resource must retain original bytes'
            total_resources += 1
            assert total_resources <= 1000, 'Unexpected total resource count'
            filename = prefix + '-' + label + '.bin'
            record = write_new(directory / filename, content)
            record.update({'kind': label, 'depth': depth,
                           'mimeType': resource.get('WebResourceMIMEType'),
                           'url': resource.get('WebResourceURL'),
                           'textEncoding': resource.get('WebResourceTextEncodingName'),
                           'originalResourceBytes': True})
            resources.append(record)
            if depth == 0 and label == 'main':
                assert record['mimeType'] in ('text/html', 'application/xhtml+xml'), record['mimeType']
                encoding = record['textEncoding'] or 'utf-8'
                main_html = content.decode(encoding, errors='strict')
        for index, frame in enumerate(subframes):
            visit(frame, prefix + '-frame-' + str(index).zfill(3), depth + 1)

    visit(archive, 'native')
    facts = HTMLFacts()
    facts.feed(main_html)
    facts.close()
    return {
        'webArchivePlistParsed': True,
        'rootKeys': sorted(archive),
        'resourceCountIncludingMain': total_resources,
        'resources': resources,
        'htmlObservations': {
            'tags': dict(facts.tags), 'directions': dict(facts.directions),
            'inlineStyleCount': len(facts.styles), 'inlineStyles': facts.styles,
            'imageSources': facts.image_sources,
            'textSHA256': sha(''.join(facts.text).encode('utf-8')),
            'text': ''.join(facts.text),
        },
        'richFidelityAcceptance': 'Requires comparison with independently retained synthetic source evidence',
        'pdfAttachmentAcceptance': 'OPEN; F-RICH has no independently seeded PDF asset; native p70 type is unproven',
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('run_directory', type=pathlib.Path)
    parser.add_argument('new_output_directory', type=pathlib.Path)
    args = parser.parse_args()
    run = args.run_directory.resolve(strict=True)
    destination = args.new_output_directory
    assert not destination.exists(), 'Refuse to replace an earlier inspection'
    destination.mkdir(parents=False)
    result = {'schemaVersion': 1, 'scope': SCOPE,
              'purpose': 'Native raw WebArchive diagnostic; not Notebook import/ACK or shipping sync acceptance',
              'status': 'FAILED_OR_INCOMPLETE', 'records': [],
              'inputOriginalUnmodified': True, 'errors': []}
    try:
        original_path = run / 'CLI-OUTPUT.txt'
        retained_path = run / 'CLI-OUTPUT-RETAINED.txt'
        assert original_path.is_file() and not original_path.is_symlink()
        assert 0 < original_path.stat().st_size <= MAX_CARRIER
        data = original_path.read_bytes()
        assert retained_path.is_file() and not retained_path.is_symlink()
        assert retained_path.read_bytes() == data, 'Native carrier retained copy differs'
        result['carrier'] = {'originalPath': str(original_path), 'bytes': len(data), 'sha256': sha(data)}
        execution = json.loads((run / 'RUN-RESULT.json').read_text())
        result['nativeExecution'] = {k: execution[k] for k in (
            'exitCode', 'terminationReason', 'sourceMetadataUnchanged', 'nativeUUID', 'dispatchCount')}
        assert execution['exitCode'] == 0 and execution['terminationReason'] is None
        assert execution['dispatchCount'] == 1 and execution['sourceMetadataUnchanged'] is True
        before = json.loads((run / 'FRESH-ADMISSION-SCOPE.json').read_text())['sourceScope']
        after = json.loads((run / 'SOURCE-SCOPE-AFTER.json').read_text())['scope']
        assert before == after
        assert before['wholeFolderCount'] == 1
        assert before['accountID'] == PREFIX.replace('/ICNote/', '/ICAccount/') + 'p6'
        assert before['folderID'] == PREFIX.replace('/ICNote/', '/ICFolder/') + 'p68'
        assert before['folderName'] == 'NSQ-20261210-' + SCOPE
        assert {note['id']: note['title'] for note in before['notes']} == EXPECTED
        text = data.decode('utf-8', errors='strict')
        lines = text.split('\n')
        if lines[-1] == '':
            lines.pop()
        assert len(lines) == 1 and all(lines), 'Expected exactly one NDJSON record'
        seen = set()
        total = 0
        for line in lines:
            row = json.loads(line, object_pairs_hook=no_duplicate_keys)
            assert isinstance(row, dict) and set(row) == KEYS
            assert type(row['schemaVersion']) is int and row['schemaVersion'] == 1
            assert row['scope'] == SCOPE and row['captureFormat'] == 'webarchive'
            assert row['sourceIDBinding'] == BINDING
            source_id = row['originalSourceID']
            assert source_id in EXPECTED and source_id not in seen
            assert row['title'] == EXPECTED[source_id]
            seen.add(source_id)
            encoded = row['rawBase64']
            assert isinstance(encoded, str) and encoded.isascii()
            raw = base64.b64decode(encoded, validate=True)
            assert base64.b64encode(raw).decode('ascii') == encoded, 'Noncanonical Base64'
            assert 0 < len(raw) <= MAX_RECORD
            total += len(raw)
            assert total <= MAX_TOTAL
            note_id = source_id.rsplit('/', 1)[1]
            note_directory = destination / note_id
            note_directory.mkdir()
            record = {'originalSourceID': source_id, 'title': row['title'],
                      'originalNativeWebArchive': write_new(note_directory / (note_id + '.rich.webarchive'), raw)}
            result['records'].append(record)
            try:
                record['inspection'] = inspect_archive(raw, note_directory)
            except Exception as exc:
                record['inspectionError'] = repr(exc)
                result['errors'].append({'originalSourceID': source_id, 'error': repr(exc)})
        assert seen == set(EXPECTED)
        result['totalDecodedBytes'] = total
        result['inputOriginalStillSHA256'] = sha(original_path.read_bytes())
        assert result['inputOriginalStillSHA256'] == result['carrier']['sha256']
        if not result['errors']:
            result['status'] = 'NATIVE_RAW_WEBARCHIVE_BYTES_PARSED'
    except Exception as exc:
        result['errors'].append({'error': repr(exc)})
    path = destination / 'INSPECTION.json'
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'status': result['status'], 'inspectionPath': str(path),
                      'inspectionSHA256': sha(path.read_bytes()), 'errors': result['errors'],
                      'records': [{k: row[k] for k in ('originalSourceID', 'originalNativeWebArchive')}
                                  for row in result['records']]}, ensure_ascii=False))
    return 0 if result['status'] == 'NATIVE_RAW_WEBARCHIVE_BYTES_PARSED' else 1


if __name__ == '__main__':
    raise SystemExit(main())
