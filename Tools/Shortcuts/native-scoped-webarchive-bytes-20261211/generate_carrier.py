#!/usr/bin/env python3
"""Derive one isolated native byte carrier from the preserved Save61 graph.

The input is a real Cherri compilation of the immutable original source. New
Base64/Join Text schemas come from the same pinned compiler. This changes only
the diagnostic transport; it neither edits nor runs an installed workflow.
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import plistlib
import uuid


NAME = 'Notebook QA edd324e7 WebArchive bytes v1'
SCOPE = 'edd324e7-2d29-453a-8f02-740d0aff92e7'
NAMESPACE = uuid.UUID('3ffe18bd-91cf-4ed6-903e-9176b701739a')
CONVERTER = '9A0E5762-597E-5C80-A032-D7E490A1FC6B'
INVENTORY = '25DCC958-DC51-53EB-B427-14981AF84EE6'
SOURCE_PREFIX = 'x-coredata://11A48086-856C-4A18-B4A9-75D50D0BC265/ICNote/'
SOURCE_BINDINGS = (
    ('NBQ edd324e7 01 English table', SOURCE_PREFIX + 'p43'),
    ('NBQ edd324e7 02 עברית ותמונה', SOURCE_PREFIX + 'p45'),
    ('NBQ edd324e7 03 PDF', SOURCE_PREFIX + 'p46'),
)
ORIGINAL_SHA256 = 'bb5928d6fbe5831f3fbe9385d1f62dff8e905c56f3acfa3da5ddae9f17cfe8f2'
SCHEMA_SHA256 = '874cc2153ff3e8afd5d534283de65b86c0f11456416c5896cb6102f7c023288b'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()


def uid(label):
    return str(uuid.uuid5(NAMESPACE, 'webarchive-bytes-v1/' + label)).upper()


def ref(label):
    return {'Type': 'ActionOutput', 'OutputUUID': uid(label), 'OutputName': label}


def attachment(value):
    return {'Value': value, 'WFSerializationType': 'WFTextTokenAttachment'}


def variable(name):
    return {'Type': 'Variable', 'VariableName': name}


def tokens(prefix='', value=None, suffix=''):
    attachments = {}
    text = prefix
    if value is not None:
        offset = len(prefix.encode('utf-16-le')) // 2
        text += '\ufffc'
        attachments['{%d, 1}' % offset] = value
    text += suffix
    return {'Value': {'string': text, 'attachmentsByRange': attachments},
            'WFSerializationType': 'WFTextTokenString'}


def parameters(action):
    return action['WFWorkflowActionParameters']


def derive(template, label, **changes):
    action = copy.deepcopy(template)
    action.setdefault('WFWorkflowActionParameters', {})['UUID'] = uid(label)
    parameters(action).update(changes)
    return action


def build(original, schemas):
    actions = original['WFWorkflowActions']
    assert len(actions) == 61
    by = {parameters(a).get('UUID'): a for a in actions}
    schema = {a['WFWorkflowActionIdentifier']: a for a in schemas['WFWorkflowActions']}
    converter = by[CONVERTER]
    assert converter['WFWorkflowActionIdentifier'] == 'is.workflow.actions.gettypeaction'
    assert parameters(converter)['WFFileType'] == 'com.apple.webarchive'
    assert parameters(converter)['WFInput'] == attachment(variable('Repeat Item'))
    encode_schema = schema['is.workflow.actions.base64encode']
    assert parameters(encode_schema)['WFEncodeMode'] == 'Encode'
    assert parameters(encode_schema)['WFBase64LineBreakMode'] == 'None'
    join_schema = schema['is.workflow.actions.text.combine']
    assert parameters(join_schema)['WFTextSeparator'] == 'New Lines'

    # Every original scope guard remains an exact native action dictionary.
    out = copy.deepcopy(actions[:41])
    nothing, set_variable, loop_start = actions[41:44]
    append_variable = by['C01EC69F-1EEE-52C9-A115-B2A267E86961']
    title_template = by['93B84BF0-AFAF-512D-A8A5-CDC05397EF6E']
    count_template = next(a for a in actions[49:] if a['WFWorkflowActionIdentifier'] == 'is.workflow.actions.count')
    text_template = by['1F05744A-F738-5979-88D6-C8246FF6BD22']
    output_template = next(a for a in actions if a['WFWorkflowActionIdentifier'] == 'is.workflow.actions.output')
    end_template = next(a for a in actions if a['WFWorkflowActionIdentifier'] == 'is.workflow.actions.conditional' and parameters(a)['WFControlFlowMode'] == 2)
    repeat_end = next(a for a in actions[44:] if a['WFWorkflowActionIdentifier'] == 'is.workflow.actions.repeat.each' and parameters(a)['WFControlFlowMode'] == 2)
    guard_template = next(a for a in actions if a['WFWorkflowActionIdentifier'] == 'is.workflow.actions.conditional' and parameters(a).get('WFConditionalActionString') == '3' and parameters(a).get('WFCondition') == 5)
    exact_conditions = {parameters(a).get('WFConditionalActionString'): a for a in actions[:41]
                        if a['WFWorkflowActionIdentifier'] == 'is.workflow.actions.conditional'
                        and parameters(a).get('WFCondition') == 4}
    loop_group = uid('native byte carrier loop')
    out.extend([
        derive(nothing, 'Initialize empty carrier rows'),
        derive(set_variable, 'Initialize carrier collection',
               WFInput=attachment(ref('Initialize empty carrier rows')), WFVariableName='Carrier rows'),
        derive(loop_start, 'Read only qualified original native Notes',
               GroupingIdentifier=loop_group, WFControlFlowMode=0,
               WFInput=attachment({'Type': 'ActionOutput', 'OutputUUID': INVENTORY, 'OutputName': 'Scoped Find Notes'})),
        derive(title_template, 'Current scoped title'),
        copy.deepcopy(converter),
        derive(encode_schema, 'Encode original WebArchive bytes',
               WFInput=attachment({'Type': 'ActionOutput', 'OutputUUID': CONVERTER, 'OutputName': 'File of Type'})),
    ])
    for index, (title, source_id) in enumerate(SOURCE_BINDINGS):
        group = uid('known fixture %d' % index)
        condition = derive(exact_conditions[title], 'Match known fixture %d' % index,
                           GroupingIdentifier=group,
                           WFInput={'Type': 'Variable', 'Variable': attachment(ref('Current scoped title'))})
        record = {'schemaVersion': 1, 'scope': SCOPE, 'originalSourceID': source_id,
                  'sourceIDBinding': 'verified fixed synthetic fixture; runtime metadata required',
                  'title': title, 'captureFormat': 'webarchive', 'rawBase64': '__RAW_BYTES__'}
        serialized = json.dumps(record, ensure_ascii=False, separators=(',', ':'))
        prefix, suffix = serialized.split('__RAW_BYTES__')
        row_label = 'Original byte record %d' % index
        out.extend([
            condition,
            derive(text_template, row_label,
                   WFTextActionText=tokens(prefix, ref('Encode original WebArchive bytes'), suffix)),
            derive(append_variable, 'Collect original byte record %d' % index,
                   WFInput=attachment(ref(row_label)), WFVariableName='Carrier rows'),
            derive(end_template, 'End known fixture %d' % index,
                   GroupingIdentifier=group, WFControlFlowMode=2),
        ])
    group = uid('three byte records required')
    out.extend([
        derive(repeat_end, 'End original native Notes', GroupingIdentifier=loop_group, WFControlFlowMode=2),
        derive(count_template, 'Carrier row count', Input=attachment(variable('Carrier rows')), WFCountType='Items'),
        derive(text_template, 'Carrier row count text', WFTextActionText=tokens(value=ref('Carrier row count'))),
        derive(guard_template, 'Require three carrier rows', GroupingIdentifier=group,
               WFInput={'Type': 'Variable', 'Variable': attachment(ref('Carrier row count text'))}),
        derive(output_template, 'Reject incomplete carrier rows',
               WFOutput=tokens('QA_SCOPE_REJECTED: carrier record count must be 3')),
        derive(end_template, 'End carrier count guard', GroupingIdentifier=group, WFControlFlowMode=2),
        derive(join_schema, 'Join three byte records', text=attachment(variable('Carrier rows'))),
        derive(output_template, 'Return original byte carrier', WFOutput=tokens(value=ref('Join three byte records'))),
    ])
    assert len(out) == 67
    assert out[:41] == actions[:41]
    assert next(a for a in out if parameters(a).get('UUID') == CONVERTER) == converter
    ids = [parameters(a)['UUID'] for a in out]
    assert len(ids) == len(set(ids))
    allowed = {'comment', 'filter.notes', 'count', 'gettext', 'conditional', 'output',
               'setvariable', 'repeat.each', 'nothing', 'gettypeaction', 'base64encode',
               'appendvariable', 'text.combine'}
    assert all(a['WFWorkflowActionIdentifier'] in {'is.workflow.actions.' + x for x in allowed} for a in out)
    header = {key: copy.deepcopy(value) for key, value in original.items() if key != 'WFWorkflowActions'}
    header['WFWorkflowName'] = NAME
    assert header['WFWorkflowTypes'] == [] and header['WFWorkflowTriggers'] == []
    assert header['WFWorkflowOutputContentItemClasses'] == ['WFStringContentItem']
    return header, out


def render(header, actions):
    def payload(value):
        return json.dumps(plistlib.dumps(value, sort_keys=False).decode(), ensure_ascii=False)
    lines = ['native.workflow(native.plist(%s), exact: true)' % payload(header)]
    for action in actions:
        lines.append('native.action(%s, parameters: native.plist(%s))' % (
            json.dumps(action['WFWorkflowActionIdentifier']), payload(parameters(action))))
    return '\n'.join(lines) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--original', type=Path, required=True)
    parser.add_argument('--schemas', type=Path, required=True)
    parser.add_argument('--output-directory', type=Path, required=True)
    args = parser.parse_args()
    raw_original, raw_schemas = args.original.read_bytes(), args.schemas.read_bytes()
    assert digest(raw_original) == ORIGINAL_SHA256
    assert digest(raw_schemas) == SCHEMA_SHA256
    original, schemas = plistlib.loads(raw_original), plistlib.loads(raw_schemas)
    header, actions = build(original, schemas)
    output = args.output_directory
    output.mkdir(parents=True, exist_ok=True)
    source = render(header, actions).encode()
    source_path = output / (NAME + '.cherri')
    with source_path.open('xb') as stream:
        stream.write(source)
    contract = {
        'name': NAME, 'scope': SCOPE, 'actionCount': len(actions),
        'sourceSHA256': digest(source), 'originalUnsignedSHA256': ORIGINAL_SHA256,
        'canonicalActionSchemasSHA256': SCHEMA_SHA256,
        'preservedFirst41ActionsSHA256': digest(canonical(actions[:41])),
        'preservedConverterSHA256': digest(canonical(next(a for a in actions if parameters(a)['UUID'] == CONVERTER))),
        'originalScopeActionsExactlyEqual': actions[:41] == original['WFWorkflowActions'][:41],
        'originalNativeWebArchiveConverterExactlyEqual': True,
        'workflowHeaderChangedKeys': ['WFWorkflowName'],
        'originalSave61TailRemovedUUIDs': [parameters(a)['UUID'] for a in original['WFWorkflowActions'][41:]
                                        if parameters(a)['UUID'] != CONVERTER],
        'newTailActions': actions[41:],
        'sourceBindings': [{'title': title, 'originalSourceID': source_id} for title, source_id in SOURCE_BINDINGS],
        'sourceIDQualification': 'Fixed synthetic IDs independently checked before and after the run; no production identity derivation claim.',
        'transport': 'One UTF-8 NDJSON text result; three records; native Base64 Encode with lineBreakMode None directly consumes the unchanged File-of-Type output.',
        'limits': {'maxOutputBytes': 2097152, 'maxDecodedBytesPerRecord': 524288,
                   'maxDecodedBytesTotal': 1572864, 'proposedMaxSeconds': 60,
                   'proposedMaxNewDiskBytes': 8388608, 'proposedMaxRSSBytes': 268435456},
        'nativeRun': 'NOT_RUN', 'nativeImportOrAppAcceptance': False,
        'noActions': ['Save/Open picker', 'Notes mutation', 'Notebook/AppIntent', 'ledger/outbox', 'network', 'nested shortcut'],
    }
    with (output / 'SOURCE-CONTRACT.json').open('x') as stream:
        json.dump(contract, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
    print(json.dumps({key: value for key, value in contract.items() if key not in ['newTailActions']}, ensure_ascii=False))


if __name__ == '__main__':
    main()
