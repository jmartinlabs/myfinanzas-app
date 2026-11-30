#!/usr/bin/env python3
"""Shared conservative classifier and fail-closed result gate (Python standard library).

Two questions are answered separately:

* coverage (`classify`, docs/instructions/full) — may a comparison omit application checks entirely?
* execution venue (`ci_profile`: docs/fast/full) — what does this event run?

Pull requests to main/test always use the FAST profile (baseline, typecheck, build
and the web unit suite). The complete API/SQLite suite and E2E belong to FULL over
the exact deploy-tag commit, which the TEST deployment waits for. No PR path can
select, or be escalated into, FULL: that coverage is owned by the tag.
"""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PROTECTED_NAMES = {
    'agents.md', 'claude.md', 'skill.md', 'instructions.md',
    'new_project_prompt.md',
}
PROTECTED_PATHS = {
    'specs/readme.md',
    'specs/project-rules.md',
    'docs/claude_code.md',
    'docs/guia_visual_orquestacion.md',
}
PROTECTED_PREFIXES = (
    '.agents/', '.claude/', 'templates/',
    'specs/methodology/', 'specs/guidelines/',
)
# Markdown consumed by the application/build or harness. Non-Markdown paths are
# already full; these prefixes keep functional Markdown full as well.
FUNCTIONAL_PREFIXES = (
    'apps/', 'packages/', 'tests/', 'scripts/', '.github/', 'specs/fixtures/',
    'build/', 'dist/',
)
PROMPT_BACKUP = re.compile(r'prompt_backup.*\.md$')
DEPLOY_TAG = re.compile(
    r'refs/tags/deploy-test-v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$')


def _valid_rel_parts(path):
    if not isinstance(path, str) or not path or '\\' in path:
        return None
    parts = path.split('/')
    if not all(p not in ('', '.', '..') for p in parts):
        return None
    return parts


def _is_protected_operational_md(lower, name):
    return (
        name in PROTECTED_NAMES
        or bool(PROMPT_BACKUP.fullmatch(name))
        or lower in PROTECTED_PATHS
        or any(lower.startswith(prefix) for prefix in PROTECTED_PREFIXES)
    )


def docs_path(path):
    # Documentation Markdown in any directory, except operational/harness files
    # and Markdown consumed by application/build paths. Non-Markdown is full.
    parts = _valid_rel_parts(path)
    if parts is None:
        return False
    lower = path.lower()
    name = parts[-1].lower()
    if not lower.endswith('.md'):
        return False
    if (_is_protected_operational_md(lower, name)
            or any(lower.startswith(prefix) for prefix in FUNCTIONAL_PREFIXES)):
        return False
    return True


def instructions_path(path):
    # Operational Markdown already protected from docs_path (instructions, skills,
    # methodology, guidelines, templates). Non-Markdown or functional paths stay full.
    parts = _valid_rel_parts(path)
    if parts is None:
        return False
    lower = path.lower()
    name = parts[-1].lower()
    if not lower.endswith('.md'):
        return False
    if any(lower.startswith(prefix) for prefix in FUNCTIONAL_PREFIXES):
        return False
    return _is_protected_operational_md(lower, name)


def classify_paths(paths):
    if not paths:
        return 'full'
    if all(docs_path(p) for p in paths):
        return 'docs'
    if all(instructions_path(p) for p in paths):
        return 'instructions'
    return 'full'


# Path-derived harness selection for FAST. A regression suite reads a bounded set
# of inputs; a comparison that changes none of them cannot regress it, so FAST
# runs only the suites whose declared inputs it touches. FULL at the deploy tag
# always runs every suite, and an undeclared path fails closed to all of them.
APPLICATION_ONLY = ('apps/', 'tests/')
# Harness contract inputs owned by no single suite: instructions, templates,
# methodology and the harness scripts themselves always select every suite.
CONTRACT_INPUTS = ('templates/', '.agents/', 'specs/methodology/', 'specs/guidelines/',
                   'specs/project-rules.md', 'AGENTS.md', 'CLAUDE.md', 'scripts/', '.claude/', '.opencode/', '.gitignore')
HARNESS_INPUTS = (
    ('test-validator', ('README.md', 'NEW_PROJECT_PROMPT.md', 'docs/', '.codex/',
                        '.github/workflows/', 'specs/README.md')),
    ('test-checks', ('package.json', 'bun.lock', 'apps/api/package.json',
                     'apps/web/package.json', '.github/workflows/', 'specs/methodology/ci-policy.md')),
    ('test-verification', ('.github/workflows/',)),
    ('test-evidence', ()),
    ('test-release', ('infra/', 'package.json', 'bun.lock', '.github/workflows/')),
)


def within(path, inputs):
    return any(path == entry or (entry.endswith('/') and path.startswith(entry))
               for entry in inputs)


def harness_suites(paths):
    """Harness regressions an already-verified change list requires.

    Unknown, malformed or absent paths select every suite: the omission must be
    proved by a readable comparison, never inferred from missing data.
    """
    names = tuple(name for name, _ in HARNESS_INPUTS)
    if not isinstance(paths, (list, tuple)) or not paths:
        return names
    for path in paths:
        if (not isinstance(path, str) or not path or '\\' in path
                or any(part in ('', '.', '..') for part in path.split('/'))):
            return names
        if any(path.startswith(prefix) for prefix in CONTRACT_INPUTS):
            return names
    if not all(any(path.startswith(prefix) for prefix in APPLICATION_ONLY)
               or any(within(path, inputs) for _, inputs in HARNESS_INPUTS)
               for path in paths):
        return names
    return tuple(name for name, inputs in HARNESS_INPUTS
                 if any(within(path, inputs) for path in paths))


ALLOWED_BLOB_MODES = frozenset(('100644', '100755'))
ZERO_SHA = '0' * 40
SHA40_RE = re.compile(r'[0-9a-f]{40}')


def _is_blob_sha(sha):
    return bool(SHA40_RE.fullmatch(sha)) and sha != ZERO_SHA


def raw_records_paths_and_blobs(data):
    """Consume Git --raw --no-abbrev -z bytes; reject non-regular modes, copies, bad SHAs and bad records."""
    try:
        if not isinstance(data, bytes) or not data or not data.endswith(b'\0'):
            return None, None, None
        tokens = data[:-1].decode('utf-8', errors='strict').split('\0')
        records = []
        paths = []
        blobs = set()
        i = 0
        while i < len(tokens):
            meta = tokens[i]
            i += 1
            if not meta.startswith(':'):
                return None, None, None
            parts = meta[1:].split(' ')
            if len(parts) != 5:
                return None, None, None
            src_mode, dst_mode, src_sha, dst_sha, status = parts
            if status == 'A':
                if src_mode != '000000' or dst_mode not in ALLOWED_BLOB_MODES:
                    return None, None, None
                if src_sha != ZERO_SHA or not _is_blob_sha(dst_sha):
                    return None, None, None
                count = 1
            elif status == 'D':
                if dst_mode != '000000' or src_mode not in ALLOWED_BLOB_MODES:
                    return None, None, None
                if dst_sha != ZERO_SHA or not _is_blob_sha(src_sha):
                    return None, None, None
                count = 1
            elif status == 'M':
                if src_mode not in ALLOWED_BLOB_MODES or dst_mode not in ALLOWED_BLOB_MODES:
                    return None, None, None
                if not _is_blob_sha(src_sha) or not _is_blob_sha(dst_sha):
                    return None, None, None
                count = 1
            elif re.fullmatch(r'R(?:100|[1-9]?[0-9])', status):
                if src_mode not in ALLOWED_BLOB_MODES or dst_mode not in ALLOWED_BLOB_MODES:
                    return None, None, None
                if not _is_blob_sha(src_sha) or not _is_blob_sha(dst_sha):
                    return None, None, None
                count = 2
            else:
                return None, None, None
            if len(tokens) - i < count:
                return None, None, None
            rec_paths = tuple(tokens[i:i + count])
            if any(not p for p in rec_paths):
                return None, None, None
            records.append(rec_paths)
            paths.extend(rec_paths)
            i += count
            for sha in (src_sha, dst_sha):
                if sha != ZERO_SHA:
                    blobs.add(sha)
        if not records:
            return None, None, None
        return records, paths, blobs
    except UnicodeError:
        return None, None, None


def raw_record_paths_and_blobs(data):
    """Consume Git --raw --no-abbrev -z bytes; return (paths, blobs) or (None, None)."""
    _, paths, blobs = raw_records_paths_and_blobs(data)
    return paths, blobs


def numstat_records(data):
    """Consume Git --numstat -z bytes; return endpoint tuples or None if binary/malformed."""
    try:
        if not isinstance(data, bytes) or not data or not data.endswith(b'\0'):
            return None
        tokens = data[:-1].decode('utf-8', errors='strict').split('\0')
        records = []
        i = 0
        while i < len(tokens):
            entry = tokens[i]
            i += 1
            parts = entry.split('\t', 2)
            if len(parts) != 3:
                return None
            added, deleted, rest = parts
            if not re.fullmatch(r'[0-9]+', added) or not re.fullmatch(r'[0-9]+', deleted):
                return None
            if rest == '':
                if len(tokens) - i < 2:
                    return None
                src_path, dst_path = tokens[i], tokens[i + 1]
                i += 2
                if not src_path or not dst_path:
                    return None
                records.append((src_path, dst_path))
            else:
                records.append((rest,))
        return records or None
    except UnicodeError:
        return None


def numstat_has_binary(data):
    """True if Git --numstat -z reports any binary diff ('-\\t-\\t') or is malformed."""
    return numstat_records(data) is None


def record_paths(data):
    """Consume Git --name-status -z bytes, retaining both rename endpoints (copies rejected)."""
    try:
        if not isinstance(data, bytes) or not data or not data.endswith(b'\0'):
            return None
        tokens = data[:-1].decode('utf-8', errors='strict').split('\0')
        paths = []
        i = 0
        while i < len(tokens):
            status = tokens[i]
            i += 1
            if status in ('A', 'M', 'D'):
                count = 1
            elif re.fullmatch(r'R(?:100|[1-9]?[0-9])', status):
                count = 2
            else:
                return None
            if len(tokens) - i < count:
                return None
            paths.extend(tokens[i:i + count])
            i += count
        return paths or None
    except UnicodeError:
        return None


def classify_records(data):
    return classify_paths(record_paths(data))


def git(root, *args):
    return subprocess.check_output(['git', '-C', str(root), *args], stderr=subprocess.PIPE)


def is_ancestor(root, ancestor, descendant):
    """True only when Git confirms a complete, existing ancestor relationship."""
    return subprocess.run(['git', '-C', str(root), 'merge-base', '--is-ancestor',
                           ancestor, descendant], stdout=subprocess.DEVNULL,
                          stderr=subprocess.PIPE).returncode == 0


def changed_paths(root, base, head, *, pull_request=False):
    """Paths of a verified commit comparison, or None when it is unverifiable."""
    try:
        if not all(isinstance(s, str) and _is_blob_sha(s) for s in (base, head)):
            return None
        if git(root, 'rev-parse', '--is-shallow-repository').strip() != b'false':
            return None
        for sha in (base, head):
            git(root, 'cat-file', '-e', sha + '^{commit}')
        if pull_request:
            base = git(root, 'merge-base', base, head).decode().strip()
        elif not is_ancestor(root, base, head):
            return None
        diff_opts = ('--find-renames', '--ignore-submodules=none', '--no-ext-diff', '--no-textconv')
        raw = git(root, 'diff', '--raw', '--no-abbrev', '-z', *diff_opts, base, head, '--')
        raw_records, paths, blobs = raw_records_paths_and_blobs(raw)
        if not paths:
            return None
        numstat = git(root, 'diff', '--numstat', '-z', *diff_opts, base, head, '--')
        ns_records = numstat_records(numstat)
        if ns_records is None or sorted(raw_records) != sorted(ns_records):
            return None
        if classify_paths(paths) in ('docs', 'instructions'):
            for sha in blobs:
                if b'\0' in git(root, 'cat-file', 'blob', sha):
                    return None
        return paths
    except (OSError, subprocess.SubprocessError, UnicodeError):
        return None


def classify_git(root, base, head, *, pull_request=False):
    """Only complete, verified commit comparisons may opt out of full checks."""
    result = classify_paths(changed_paths(root, base, head, pull_request=pull_request))
    if pull_request and result == 'instructions':
        return 'full'
    return result


def classify_event_range(root, event_name, event):
    try:
        if event_name == 'pull_request':
            pr = event['pull_request']
            res = classify_git(root, pr['base']['sha'], pr['head']['sha'], pull_request=True)
            return 'docs' if res == 'docs' else 'full'
        if event_name == 'push':
            # Deploy tags carry no comparable "before" and must never borrow a
            # documentation-only exemption from an arbitrary old commit.
            if str(event.get('ref', '')).startswith('refs/tags/'):
                return 'full'
            res = classify_git(root, event['before'], event['after'])
            return 'docs' if res == 'docs' else 'full'
    except (KeyError, TypeError):
        pass
    return 'full'


def _valid_push_ref(ref):
    return isinstance(ref, str) and ref.startswith('refs/heads/') and len(ref) > len('refs/heads/')


def classify_event(root, event_name, event, checkout_ref=None):
    if not isinstance(checkout_ref, str) or not checkout_ref:
        return 'full'
    original = classify_event_range(root, event_name, event)
    if original != 'docs':
        return 'full'
    try:
        actual_head = git(root, 'rev-parse', 'HEAD').decode().strip()
        if event_name == 'push':
            if not _valid_push_ref(event.get('ref')):
                return 'full'
            expected = event['after']
            if not isinstance(expected, str) or not _is_blob_sha(expected):
                return 'full'
            if checkout_ref != expected or actual_head != expected:
                return 'full'
            if git(root, 'rev-parse', 'HEAD').decode().strip() != expected:
                return 'full'
            return 'docs'
        if event_name == 'pull_request':
            pr = event['pull_request']
            base = pr['base']['sha']
            head = pr['head']['sha']
            if re.fullmatch(r'refs/pull/[1-9][0-9]*/merge', checkout_ref):
                merge_head = actual_head
                if git(root, 'rev-parse', merge_head + '^2').decode().strip() != head:
                    return 'full'
                tested_base = git(root, 'rev-parse', merge_head + '^1').decode().strip()
                if tested_base != base and not is_ancestor(root, base, tested_base):
                    return 'full'
                # Classify the integrated merge tree (HEAD^1..HEAD), not just base..head.
                if classify_git(root, tested_base, merge_head) != 'docs':
                    return 'full'
                if git(root, 'rev-parse', 'HEAD').decode().strip() != merge_head:
                    return 'full'
                return 'docs'
            if SHA40_RE.fullmatch(checkout_ref) and checkout_ref == head and actual_head == head:
                if git(root, 'rev-parse', 'HEAD').decode().strip() != head:
                    return 'full'
                return 'docs'
            return 'full'
    except (OSError, subprocess.SubprocessError, UnicodeError, KeyError, TypeError):
        return 'full'
    return 'full'


def ci_comparison(root, event_name, event, checkout_ref=None):
    """Profile plus the verified changed paths behind it (None: unverifiable).

    PR: docs only for a verified documentation-only diff, otherwise FAST.
    FULL is selected by the deploy tag (exact commit) and by manual dispatch.
    No PR comparison, however sensitive the paths, escalates: API/SQLite and E2E
    run once per deploy candidate instead of once per pull request.
    """
    if event_name == 'workflow_dispatch':
        return 'full', None
    if event_name == 'push':
        ref = event.get('ref')
        after = event.get('after', '')
        if not re.fullmatch(r'[0-9a-f]{40}', after) or after == '0' * 40:
            raise ValueError('deleted or invalid push ref')
        if isinstance(ref, str) and ref.startswith('refs/tags/deploy-test-v'):
            # Deploy tags always run full over the exact tagged commit. The tag
            # ref (not the raw event SHA, which may be a tag object) is the
            # verified checkout ref, so resolve both to the same commit.
            if not DEPLOY_TAG.fullmatch(ref):
                raise ValueError('malformed deploy tag')
            try:
                tag_kind = git(root, 'cat-file', '-t', ref).strip()
            except (OSError, subprocess.SubprocessError):
                raise ValueError('deploy tag is unavailable')
            if tag_kind != b'tag':
                raise ValueError('deploy tag must be annotated')
            if checkout_ref != ref:
                raise ValueError('deploy tag checkout differs from the event')
            try:
                tagged = git(root, 'rev-parse', after + '^{commit}').decode().strip()
                head = git(root, 'rev-parse', 'HEAD').decode().strip()
            except (OSError, subprocess.SubprocessError):
                raise ValueError('deploy tag commit is unavailable')
            if head != tagged:
                raise ValueError('deploy tag checkout differs from the tag commit')
            return 'full', None
        # main/test push compatibility is retained for historical agent runs;
        # the workflows no longer trigger postmerge pushes.
        if ref not in ('refs/heads/main', 'refs/heads/test'):
            raise ValueError('only main/test pushes and deploy tags are supported')
        if git(root, 'rev-parse', 'HEAD').decode().strip() != after or checkout_ref != after:
            raise ValueError('postmerge snapshot differs from event')
        before = event.get('before')
        if not re.fullmatch(r'[0-9a-f]{40}', before or '') or before == '0' * 40:
            return 'fast', None
        try:
            git(root, 'merge-base', '--is-ancestor', before, event['after'])
            paths = changed_paths(root, before, event['after'])
            return ('docs' if paths and all(docs_path(path) for path in paths) else 'fast'), paths
        except (OSError, subprocess.SubprocessError):
            return 'fast', None
    if event_name != 'pull_request':
        raise ValueError('unsupported CI event')
    pr = event.get('pull_request', {})
    if pr.get('base', {}).get('ref') not in ('main', 'test'):
        raise ValueError('only PRs targeting main or test are supported')
    # The selected profile is FAST unless the verified merge ref proves the whole
    # PR is documentation. Unverified data never opts out: it only loses docs.
    try:
        head = pr['head']['sha']; base = pr['base']['sha']
        if not re.fullmatch(r'refs/pull/[1-9][0-9]*/merge', checkout_ref or ''):
            return 'fast', None
        merge_head = git(root, 'rev-parse', 'HEAD').decode().strip()
        if git(root, 'rev-parse', merge_head + '^2').decode().strip() != head:
            raise ValueError('integration head changed')
        if git(root, 'status', '--porcelain=v1', '-z', '--untracked-files=all'):
            # A local dirty snapshot cannot inherit a committed docs comparison.
            return 'fast', None
        tested_base = git(root, 'rev-parse', merge_head + '^1').decode().strip()
        if tested_base != base:
            # A queued run can fetch a merge ref rebuilt on a newer integration
            # base (main or test), so the event snapshot may be an older base.
            # Only a base that advanced from that snapshot is legitimate; a
            # rewritten, divergent or older merge ref still fails closed.
            if not is_ancestor(root, base, tested_base):
                raise ValueError('event base is not an ancestor of the tested integration base')
        paths = changed_paths(root, tested_base, merge_head)
        if git(root, 'rev-parse', 'HEAD').decode().strip() != merge_head:
            raise ValueError('integration head changed')
        if git(root, 'status', '--porcelain=v1', '-z', '--untracked-files=all'):
            return 'fast', None
        return ('docs' if paths and all(docs_path(path) for path in paths) else 'fast'), paths
    except (OSError, subprocess.SubprocessError, KeyError, TypeError):
        return 'fast', None


def ci_profile(root, event_name, event, checkout_ref=None):
    return ci_comparison(root, event_name, event, checkout_ref)[0]


def ci_result_ok(profile, states):
    if profile not in ('docs', 'fast', 'full'):
        return False
    expected = {name: 'success' for name in ('context', 'snapshot', 'plan', 'baseline', 'verify')}
    expected.update({name: 'success' if profile != 'docs' else 'skipped' for name in ('bun', 'install')})
    expected['prepare'] = 'success' if profile == 'full' else 'skipped'
    expected['browser'] = 'success' if profile == 'full' else 'skipped'
    return states == expected


def result_ok(classification, baseline, full):
    return baseline == 'success' and (
        (classification in ('docs', 'instructions') and full == 'skipped')
        or (classification == 'full' and full == 'success'))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    classifier = sub.add_parser('classify')
    classifier.add_argument('--base')
    classifier.add_argument('--head')
    classifier.add_argument('--pull-request', action='store_true')
    sub.add_parser('result')
    args = parser.parse_args(argv)
    if args.command == 'result':
        ci_class = os.getenv('CI_CLASS')
        ok = ci_class != 'instructions' and result_ok(ci_class, os.getenv('CI_BASELINE'), os.getenv('CI_FULL'))
        print('CI required result: ' + ('PASS' if ok else 'FAIL'))
        return 0 if ok else 1
    if args.base is not None or args.head is not None:
        classification = classify_git(ROOT, args.base, args.head, pull_request=args.pull_request)
    else:
        try:
            event = json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text())
            classification = classify_event(ROOT, os.getenv('GITHUB_EVENT_NAME'), event,
                                             os.getenv('CI_CHECKOUT_REF'))
        except (OSError, ValueError, KeyError):
            classification = 'full'
    print(classification)
    return 0


if __name__ == '__main__':
    sys.exit(main())
