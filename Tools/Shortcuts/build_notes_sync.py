#!/usr/bin/env python3
"""Build the reviewable Notebook Notes Sync workflow; sign the plist with Apple's shortcuts CLI.

Only Apple's Notes actions read/write Notes. Notebook receives the completed export and
leases outgoing create/append operations. No databases, credentials, or note content live here.
"""
from __future__ import annotations

import argparse
import json
import plistlib
import uuid
from pathlib import Path

NAMESPACE = uuid.UUID('fa90e970-70ec-4d28-ab66-3a8baae620eb')


def uid(name):
    return str(uuid.uuid5(NAMESPACE, name)).upper()


def variable(name, aggrandizements=None):
    result = {'Type': 'Variable', 'VariableName': name}
    if aggrandizements:
        result['Aggrandizements'] = aggrandizements
    return result


def output(name):
    return {'Type': 'ActionOutput', 'OutputUUID': uid(name), 'OutputName': name}


def attachment(value):
    return {'Value': value, 'WFSerializationType': 'WFTextTokenAttachment'}


def tokens(*parts):
    text = ''
    refs = {}
    for part in parts:
        if isinstance(part, str):
            text += part
        else:
            refs['{%d, 1}' % (len(text.encode('utf-16-le')) // 2)] = part
            text += '\ufffc'
    return {'Value': {'string': text, 'attachmentsByRange': refs}, 'WFSerializationType': 'WFTextTokenString'}


def property_value(name, key, label):
    return variable(name, [{'Type': 'WFPropertyVariableAggrandizement', 'PropertyUserInfo': key, 'PropertyName': label}])


DATE_FORMAT = {'Type': 'WFDateFormatVariableAggrandizement', 'WFISO8601IncludeTime': True, 'WFDateFormatStyle': 'ISO 8601'}


def formatted_date(value):
    value = dict(value)
    value['Aggrandizements'] = list(value.get('Aggrandizements', [])) + [DATE_FORMAT]
    return value


def build(bundle, team, notes_bundle):
    actions = []

    def action(identifier, label, **params):
        params = {'UUID': uid(label), **params}
        actions.append({'WFWorkflowActionIdentifier': identifier, 'WFWorkflowActionParameters': params})
        return output(label)

    def builtin(identifier, label, **params):
        return action('is.workflow.actions.' + identifier, label, **params)

    def setvar(name, value):
        builtin('setvariable', 'Set ' + name, WFVariableName=name, WFInput=attachment(value))

    def appendvar(name, value, label):
        builtin('appendvariable', label, WFVariableName=name, WFInput=attachment(value))

    def text(name, *parts):
        return builtin('gettext', name, WFTextActionText=tokens(*parts))

    def condition(name, value, code, comparison=None, numeric=False):
        params = {'GroupingIdentifier': uid(name + ' group'), 'WFControlFlowMode': 0, 'WFCondition': code,
                  'WFInput': {'Type': 'Variable', 'Variable': attachment(value)}}
        if comparison is not None:
            params['WFNumberValue' if numeric else 'WFConditionalActionString'] = comparison
        builtin('conditional', name, **params)

    def otherwise(name):
        builtin('conditional', name + ' otherwise', GroupingIdentifier=uid(name + ' group'), WFControlFlowMode=1)

    def end_if(name):
        builtin('conditional', name + ' end', GroupingIdentifier=uid(name + ' group'), WFControlFlowMode=2)

    def repeat(name, value):
        builtin('repeat.each', name, GroupingIdentifier=uid(name + ' group'), WFControlFlowMode=0, WFInput=attachment(value))

    def end_repeat(name):
        builtin('repeat.each', name + ' end', GroupingIdentifier=uid(name + ' group'), WFControlFlowMode=2)

    def app_intent(intent_bundle, identifier, title, label, **params):
        return action(intent_bundle + '.' + identifier, label, AppIntentDescriptor={
            'AppIntentIdentifier': identifier, 'BundleIdentifier': intent_bundle, 'Name': title,
            'TeamIdentifier': team if intent_bundle == bundle else '0000000000',
        }, OpenWhenRun=False, **params)

    def bridge(mode, name, **params):
        return app_intent(bundle, 'AppleNotesSyncIntent', 'Notebook', name, action=mode, **params)

    def acknowledge(label):
        body = text(label + ' acknowledgement', '["', variable('Operation ID'), '"]')
        bridge('acknowledgeChanges', label + ' confirmed', payload=tokens(body))

    builtin('comment', 'Setup', WFCommentActionText=(
        'Notebook Notes Sync\n\nChoose an import destination in Notebook settings before the first run. '
        'This shortcut sends queued creations and explicit appends, then imports a completed Notes export. '
        'It never replaces an existing Notes body or deletes a note.\n\n'
        'Install a personal automation: App > Notes > Is Closed > Run Immediately > this shortcut. '
        'Optionally add Notebook > Is Opened. Run once manually and grant the requested Notes/Notebook permissions. '
        'Keep the workflow name Notebook Notes Sync.\n\n'
        'Do not remove acknowledgement markers while an operation is pending. '
        'A send claim does not expire. If sending is interrupted, end the previous shortcut, then use Resume interrupted send in Notebook settings before retrying.'))

    # A nonexpiring claim is atomic in Notebook; overlapping runs receive an empty list until ACK or explicit recovery.
    pending = bridge('pendingChanges', 'Claim outgoing changes')
    condition('Has outgoing operations', pending, 5, '[]')
    operations = builtin('detect.dictionary', 'Outgoing dictionaries', WFInput=attachment(pending))
    repeat('Outgoing operations', operations)
    for key, name in [('id', 'Operation ID'), ('kind', 'Operation kind'), ('sourceNoteID', 'Source identity'),
                      ('title', 'Operation title'), ('markdown', 'Operation text'), ('marker', 'Operation marker')]:
        value = builtin('getvalueforkey', 'Get ' + key, WFDictionaryKey=key, WFGetDictionaryValueType='Value', WFInput=attachment(variable('Repeat Item')))
        setvar(name, value)
    nothing = builtin('nothing', 'Empty matching results')
    setvar('Already applied', nothing)
    setvar('Matching notes', nothing)
    condition('Append needs a source date', variable('Operation kind'), 4, 'append')
    source_date = builtin('text.replace', 'Source creation timestamp', WFInput=tokens(variable('Source identity')),
                          WFReplaceTextFind='^created:', WFReplaceTextReplace='', WFReplaceTextRegularExpression=True)
    parsed_date = builtin('detect.date', 'Parsed source creation date', WFInput=attachment(source_date))
    source_date = text('Source date in current timezone', formatted_date(parsed_date))
    setvar('Expected creation date', source_date)
    end_if('Append needs a source date')

    candidates = builtin('filter.notes', 'Notes for retry check', WFContentItemLimitEnabled=False)
    repeat('Check Notes for operation', candidates)
    body = builtin('getmarkdownfromrichtext', 'Existing note text', WFInput=attachment(variable('Repeat Item 2')))
    # Markdown can escape brackets; the UUID itself survives both rich-text and Markdown conversion.
    condition('Operation marker already saved', body, 99, tokens(variable('Operation ID')))
    appendvar('Already applied', variable('Repeat Item 2'), 'Record applied marker')
    end_if('Operation marker already saved')
    condition('Match append source only', variable('Operation kind'), 4, 'append')
    created = text('Candidate creation date', formatted_date(property_value('Repeat Item 2', 'creationDate', 'Creation Date')))
    condition('Creation date matches', created, 4, tokens(variable('Expected creation date')))
    appendvar('Matching notes', variable('Repeat Item 2'), 'Record exact source match')
    end_if('Creation date matches')
    end_if('Match append source only')
    end_repeat('Check Notes for operation')

    condition('Already applied', variable('Already applied'), 100)
    acknowledge('Existing marker')
    otherwise('Already applied')
    outgoing_body = text('Outgoing body with retry marker', variable('Operation text'), '\n\n', variable('Operation marker'))
    condition('Create a new note', variable('Operation kind'), 4, 'create')
    created = app_intent(notes_bundle, 'CreateNoteLinkAction', 'Notes', 'Create queued note',
                         name=tokens(variable('Operation title')), contents=tokens(outgoing_body), interpretAsMarkdown=True)
    condition('Created note returned', created, 100)
    acknowledge('New note')
    end_if('Created note returned')
    otherwise('Create a new note')
    condition('Append operation', variable('Operation kind'), 4, 'append')
    count = builtin('count', 'Source match count', WFInput=attachment(variable('Matching notes')), WFCountType='Items')
    condition('Exactly one source match', count, 4, 1, numeric=True)
    matched = builtin('getitemfromlist', 'Matched source note', WFInput=attachment(variable('Matching notes')), WFItemSpecifier='First Item')
    appended = app_intent(notes_bundle, 'AppendToNoteLinkAction', 'Notes', 'Append queued text',
                          operation='append', entity=attachment(matched), text=tokens(outgoing_body),
                          interpretAsMarkdown=True, ignoreWhitespace=True)
    condition('Appended note returned', appended, 100)
    acknowledge('Appended note')
    end_if('Appended note returned')
    end_if('Exactly one source match')
    end_if('Append operation')
    end_if('Create a new note')
    end_if('Already applied')
    end_repeat('Outgoing operations')
    end_if('Has outgoing operations')

    builtin('comment', 'Completed export boundary', WFCommentActionText=(
        'Export every accessible note, collecting Markdown and images in memory. Notebook receives the files '
        'only after the loop completes. A cancelled/failed extraction never applies a partial inventory. '
        'Legacy identity includes creation date, folder and title. Renaming a legacy note keeps the old copy; historical timestamp collisions disable append. '
        'For locked notes, scans, tables, drawings or other attachments not exposed by Shortcuts, use the existing '
        'Apple Notes Markdown import. No absence is interpreted as a deletion.'))
    nothing = builtin('nothing', 'Empty export')
    setvar('Exported files', nothing)
    notes = builtin('filter.notes', 'Notes to export', WFContentItemLimitEnabled=False)
    repeat('Export Notes', notes)

    # Sanitize one chain (the supplied workflow accidentally reused its pre-sanitized outputs).
    for key, label, saved in [('title', 'Name', 'Export title'), ('folder', 'Folder', 'Export folder')]:
        cleaned = builtin('text.replace', 'Clean ' + saved, WFInput=tokens(property_value('Repeat Item', key, label)),
                          WFReplaceTextFind=r'[/\\:^\x00-\x1f]', WFReplaceTextReplace='_', WFReplaceTextRegularExpression=True)
        cleaned = builtin('text.replace', 'Visible ' + saved, WFInput=tokens(cleaned),
                          WFReplaceTextFind=r'^\.+', WFReplaceTextReplace='_', WFReplaceTextRegularExpression=True)
        setvar(saved, cleaned)
    stamp = formatted_date(property_value('Repeat Item', 'creationDate', 'Creation Date'))
    basename = text('Export base filename', stamp, '^', variable('Export folder'), '^', variable('Export title'))
    setvar('Export basename', basename)
    markdown = builtin('getmarkdownfromrichtext', 'Export Markdown', WFInput=attachment(variable('Repeat Item')))
    named = builtin('setitemname', 'Named Markdown', WFInput=attachment(markdown), WFName=tokens(variable('Export basename'), '.md'))
    appendvar('Exported files', named, 'Collect Markdown')
    images = builtin('detect.images', 'Export images', WFInput=attachment(variable('Repeat Item')))
    repeat('Export note images', images)
    image_name = builtin('getitemname', 'Image filename', WFInput=attachment(variable('Repeat Item 2')))
    # Repeat index prevents identical image names in one note from making an invalid duplicate batch.
    named_image = builtin('setitemname', 'Named image', WFInput=attachment(variable('Repeat Item 2')),
                          WFName=tokens(variable('Export basename'), '^', variable('Repeat Index 2'), '-', image_name))
    appendvar('Exported files', named_image, 'Collect image')
    end_repeat('Export note images')
    end_repeat('Export Notes')
    count = builtin('count', 'Export file count', WFInput=attachment(variable('Exported files')), WFCountType='Items')
    condition('Completed nonempty export', count, 2, 0, numeric=True)
    bridge('importFiles', 'Import completed Notes export', files=attachment(variable('Exported files')))
    end_if('Completed nonempty export')

    workflow = {
        'WFWorkflowName': 'Notebook Notes Sync', 'WFWorkflowClientVersion': '5114.0.8.3',
        'WFWorkflowMinimumClientVersion': 1113, 'WFWorkflowMinimumClientVersionString': '1113',
        'WFWorkflowIcon': {'WFWorkflowIconStartColor': 4282601983, 'WFWorkflowIconGlyphNumber': 61440},
        'WFWorkflowActions': actions, 'WFWorkflowTypes': [], 'WFWorkflowImportQuestions': [],
        'WFWorkflowInputContentItemClasses': [], 'WFWorkflowOutputContentItemClasses': [],
        'WFWorkflowHasOutputFallback': False, 'WFWorkflowHasShortcutInputVariables': False,
        'WFQuickActionSurfaces': [],
    }
    validate(workflow)
    return workflow


def validate(workflow):
    actions = workflow['WFWorkflowActions']
    seen = set()
    stack = []
    for action in actions:
        parameters = action['WFWorkflowActionParameters']
        identifier = parameters['UUID']
        if identifier in seen:
            raise ValueError('Duplicate action UUID: ' + identifier)
        seen.add(identifier)
        if 'WFControlFlowMode' in parameters:
            mode, group = parameters['WFControlFlowMode'], parameters['GroupingIdentifier']
            if mode == 0:
                stack.append(group)
            elif not stack or stack[-1] != group:
                raise ValueError('Unbalanced control flow')
            elif mode == 2:
                stack.pop()
    if stack:
        raise ValueError('Unclosed control flow')
    def refs(value):
        if isinstance(value, dict):
            if value.get('Type') == 'ActionOutput' and value.get('OutputUUID') not in seen:
                raise ValueError('Unresolved output reference')
            for item in value.values():
                refs(item)
        elif isinstance(value, list):
            for item in value:
                refs(item)
    refs(workflow)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle', default='com.davidpovarsky.NotebookHebrew')
    parser.add_argument('--team', required=True, help='Apple developer team ID of the installed Notebook build')
    parser.add_argument('--notes-bundle', default='com.apple.mobilenotes', help='Use com.apple.Notes for a Mac-only variant')
    parser.add_argument('--output', type=Path, default=Path(__file__).with_name('Notebook-Notes-Sync.unsigned.shortcut'))
    parser.add_argument('--check', action='store_true', help='Verify the committed unsigned artifact is reproducible')
    parser.add_argument('--json', type=Path, help='Optionally write a readable JSON representation')
    args = parser.parse_args()
    workflow = build(args.bundle, args.team, args.notes_bundle)
    data = plistlib.dumps(workflow, fmt=plistlib.FMT_BINARY, sort_keys=False)
    if args.check:
        if not args.output.exists() or args.output.read_bytes() != data:
            raise SystemExit('Regenerate ' + str(args.output))
    else:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_bytes(data)
    if args.json:
        args.json.write_text(json.dumps(workflow, indent=2, ensure_ascii=False) + '\n')
    print(f'Validated {len(workflow["WFWorkflowActions"])} actions; {"verified" if args.check else "wrote"} {args.output.name} (unsigned)')


if __name__ == '__main__':
    main()
