#!/usr/bin/env python3
"""Derive one read-only p69 carrier from the preserved actual 67-action carrier.

This writes source artifacts only. It does not compile, sign, import or run.
The native converter and encoder are reused byte-for-byte as action dictionaries.
"""
import argparse
import copy
import hashlib
import json
import plistlib
import re
from pathlib import Path

ORIGINAL_SOURCE_SHA = 'eada5becd0681b34db4fc0d59506044662b5b511ec1c75707604cfb96b89a9a2'
ORIGINAL_COMMIT = '122842942cac31da01f5224487c18a56d7a33b0a'
NAME = 'Notebook QA 283615b0 F-RICH WebArchive bytes v1'
SCOPE = '283615b0-6031-4a7d-b555-bb2f9fc22b2c'
TITLE = 'עשיר / Rich'
PREFIX = 'x-coredata://11A48086-856C-4A18-B4A9-75D50D0BC265/'
NOTE_ID = PREFIX + 'ICNote/p69'
FOLDER_ID = PREFIX + 'ICFolder/p68'
ACCOUNT_ID = PREFIX + 'ICAccount/p6'
FOLDER_NAME = 'NSQ-20261210-' + SCOPE
KEPT = list(range(0, 9)) + list(range(13, 23)) + list(range(31, 35)) + list(range(41, 51)) + list(range(59, 67))
CHANGED = {0, 1, 4, 5, 16, 19, 47, 48, 62, 63, 66}

def digest(data):
    return hashlib.sha256(data).hexdigest()

def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()

def parameters(action):
    return action['WFWorkflowActionParameters']

def parse_original(raw):
    assert digest(raw) == ORIGINAL_SOURCE_SHA, 'Original source changed'
    lines = raw.decode('utf-8').splitlines()
    quoted = r'("(?:\\.|[^"\\])*")'
    match = re.fullmatch(r'native\.workflow\(native\.plist\(' + quoted + r'\), exact: true\)', lines[0])
    assert match, 'Original workflow declaration differs'
    header = plistlib.loads(json.loads(match.group(1)).encode())
    actions = []
    for line in lines[1:]:
        match = re.fullmatch(r'native\.action\(' + quoted + r', parameters: native\.plist\(' + quoted + r'\)\)', line)
        assert match, 'Original native action declaration differs'
        actions.append({'WFWorkflowActionIdentifier': json.loads(match.group(1)),
                        'WFWorkflowActionParameters': plistlib.loads(json.loads(match.group(2)).encode())})
    assert len(actions) == 67
    return header, actions

def references(value):
    if isinstance(value, dict):
        if value.get('Type') == 'ActionOutput':
            yield value['OutputUUID']
        for child in value.values():
            yield from references(child)
    elif isinstance(value, list):
        for child in value:
            yield from references(child)

def render(header, actions):
    def payload(value):
        return json.dumps(plistlib.dumps(value, sort_keys=False).decode(), ensure_ascii=False)
    lines = ['native.workflow(native.plist(%s), exact: true)' % payload(header)]
    for action in actions:
        lines.append('native.action(%s, parameters: native.plist(%s))' % (
            json.dumps(action['WFWorkflowActionIdentifier']), payload(parameters(action))))
    return ('\n'.join(lines) + '\n').encode()

def build(raw):
    original_header, original = parse_original(raw)
    selected = {i: copy.deepcopy(original[i]) for i in KEPT}
    p = lambda i: parameters(selected[i])
    p(0)['WFCommentActionText'] = ('Synthetic read-only F-RICH QA. Scope ' + SCOPE +
        '. Exactly one native title and the exact dedicated folder are required. '
        'The genuine p69/p68/p6 identity must be checked before and after export. '
        'No Notebook action, Notes mutation, ledger or outbox operation. '
        'The earlier create intent remains unresolved and must never be retried.')
    template = copy.deepcopy(p(1)['WFContentItemFilter']['Value']['WFActionParameterFilterTemplates'][0])
    assert template['Property'] == 'Name' and template['Operator'] == 99
    template['Values']['String'] = TITLE
    p(1)['WFContentItemFilter']['Value']['WFActionParameterFilterTemplates'] = [template]
    p(4)['WFConditionalActionString'] = '1'
    p(5)['WFOutput']['Value']['string'] = 'QA_SCOPE_REJECTED: Inventory must contain exactly one note'
    p(16)['WFConditionalActionString'] = FOLDER_NAME
    p(19)['WFConditionalActionString'] = TITLE
    p(47)['WFConditionalActionString'] = TITLE
    row = {'schemaVersion': 1, 'scope': SCOPE, 'originalSourceID': NOTE_ID,
           'sourceIDBinding': 'verified fixed synthetic fixture; runtime metadata required',
           'title': TITLE, 'captureFormat': 'webarchive', 'rawBase64': '__RAW_BYTES__'}
    before, after = json.dumps(row, ensure_ascii=False, separators=(',', ':')).split('__RAW_BYTES__')
    prior_token = p(48)['WFTextActionText']['Value']['attachmentsByRange']
    assert len(prior_token) == 1
    token = copy.deepcopy(next(iter(prior_token.values())))
    offset = len(before.encode('utf-16-le')) // 2
    p(48)['WFTextActionText']['Value'] = {'string': before + '\ufffc' + after,
        'attachmentsByRange': {'{%d, 1}' % offset: token}}
    p(62)['WFConditionalActionString'] = '1'
    p(63)['WFOutput']['Value']['string'] = 'QA_SCOPE_REJECTED: carrier record count must be 1'
    p(66)['WFOutput']['Value']['attachmentsByRange']['{0, 1}']['OutputName'] = 'Join one byte record'
    header = copy.deepcopy(original_header)
    header['WFWorkflowName'] = NAME
    actions = [selected[i] for i in KEPT]
    assert len(actions) == 41
    assert selected[45] == original[45] and selected[46] == original[46]
    assert parameters(original[45])['WFFileType'] == 'com.apple.webarchive'
    assert parameters(original[46])['WFBase64LineBreakMode'] == 'None'
    assert parameters(original[46])['WFEncodeMode'] == 'Encode'
    for i in KEPT:
        assert (selected[i] != original[i]) == (i in CHANGED), ('Unexpected delta', i)
    seen = set()
    stack = []
    reference_count = 0
    for action in actions:
        params = parameters(action)
        action_id = params['UUID']
        assert action_id not in seen
        for target in references(params):
            assert target in seen, ('Non-backward action reference', target)
            reference_count += 1
        seen.add(action_id)
        if 'WFControlFlowMode' in params:
            key = (action['WFWorkflowActionIdentifier'], params['GroupingIdentifier'])
            if params['WFControlFlowMode'] == 0:
                stack.append(key)
            elif params['WFControlFlowMode'] == 2:
                assert stack and stack.pop() == key
            else:
                raise AssertionError('Unexpected control-flow mode')
    assert not stack
    allowed = {'comment','filter.notes','count','gettext','conditional','output','setvariable',
               'repeat.each','nothing','gettypeaction','base64encode','appendvariable','text.combine'}
    assert all(a['WFWorkflowActionIdentifier'] in {'is.workflow.actions.' + x for x in allowed} for a in actions)
    assert not any(old in canonical(actions).decode() for old in ('edd324e7', 'ICNote/p43', 'ICNote/p45', 'ICNote/p46'))
    assert header['WFWorkflowTypes'] == [] and header['WFWorkflowTriggers'] == []
    assert header['WFWorkflowOutputContentItemClasses'] == ['WFStringContentItem']
    source = render(header, actions)
    contract = {'schema':'NotebookFRichCarrierSource.v1', 'name':NAME,'scope':SCOPE,
        'sourceSHA256':digest(source),'sourceBytes':len(source),'actionCount':len(actions),
        'originalCommit':ORIGINAL_COMMIT,'originalSourceSHA256':ORIGINAL_SOURCE_SHA,
        'originalIndicesRetained':KEPT,'originalIndicesChanged':sorted(CHANGED),
        'originalConverterExactlyEqual':True,'originalEncoderExactlyEqual':True,
        'converterSHA256':digest(canonical(selected[45])),'encoderSHA256':digest(canonical(selected[46])),
        'backwardActionOutputReferences':reference_count,'balancedControlFlow':True,
        'sourceIdentity':{'accountID':ACCOUNT_ID,'folderID':FOLDER_ID,'folderName':FOLDER_NAME,
                          'noteID':NOTE_ID,'title':TITLE,'expectedWholeFolderCount':1},
        'scopeRule':'Exact native title filter, inventory count1, folder guard, title-presence guard, output count1; sourceID is a fixed genuine synthetic binding requiring independent before/after identity readback.',
        'canonicalCreateSuccessAdopted':False,'createIntentMustNotBeRetried':True,
        'sourceIdentityEvidenceCommit':'ea62f6895a267fbeaf6b294b7a1223bf8bdb60f2',
        'nativeReadResultSHA256':'5d68ca9cf9ac577abda2100f7a98b5623f8e09b0709c25d1a5ad1b064ea32b5c',
        'attachmentObservation':{'count':1,'id':PREFIX+'ICAttachment/p70','name':'missing value',
                                 'typeOrTableIdentityProven':False},
        'limits':{'maxOutputBytes':2097152,'maxDecodedBytesPerRecord':524288,
                  'maxDecodedBytesTotal':524288,'nativeSeconds':60,'wholeEnvelopeSeconds':110,
                  'maxNewDiskBytes':8388608,'maxRSSBytes':268435456},
        'compile':'NOT_RUN','sign':'NOT_RUN','import':'NOT_RUN','nativeRun':'NOT_RUN',
        'notebookImportOrACKAccepted':False,'richFidelityAccepted':False,
        'currentCompilerOwnerAcceptance':'Must be recovered or obtained for the actual pinned compile',
        'runtimeAuthorization':'No native runtime grant is supplied by this source packet',
        'noActions':['Save/Open picker','Notes mutation','Notebook/AppIntent','ledger/outbox','network','nested shortcut']}
    return source, contract, header, actions

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--original-source',type=Path,required=True)
    parser.add_argument('--output-directory',type=Path,required=True)
    args=parser.parse_args()
    source,contract,_,_=build(args.original_source.read_bytes())
    destination=args.output_directory
    assert not destination.exists(), 'Never overwrite prior source/evidence'
    destination.mkdir(parents=False)
    with (destination/(NAME+'.cherri')).open('xb') as stream:
        stream.write(source)
    with (destination/'SOURCE-CONTRACT.json').open('x') as stream:
        json.dump(contract,stream,ensure_ascii=False,indent=2)
        stream.write('\n')
    print(json.dumps({'name':NAME,'sourceSHA256':digest(source),'actionCount':41,'nativeRun':'NOT_RUN'}))

if __name__=='__main__':
    main()
