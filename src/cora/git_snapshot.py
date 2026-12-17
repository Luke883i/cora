"""Read committed Git objects with bounded batch IO; never conflate worktree with commit."""
from __future__ import annotations

import hashlib
import os
import re
import signal
import subprocess
import threading
import time
from pathlib import Path

from .evidence import make_record, make_ledger, validate_ledger

MAX_BLOB = 8 * 1024 * 1024
BATCH_BYTES = 16 * 1024 * 1024
# Source snapshot aggregation must be bounded independently of each blob/batch.
MAX_SNAPSHOT_CONTENT_BYTES = 64 * 1024 * 1024
MAX_SNAPSHOT_OBJECTS = 50000
OID = re.compile(rb'^[0-9a-f]{40}(?:[0-9a-f]{24})?$')


def original_git_env() -> dict[str, str]:
    """Bind reads to the explicit repository and original Git object graph.

    This is not host authentication, fsck or a complete Git-config sandbox.
    A real shallow checkout stays shallow; only ambient redirection is ignored.
    """
    env = os.environ.copy()
    for key in ("GIT_DIR", "GIT_COMMON_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE",
                "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES",
                "GIT_NAMESPACE", "GIT_SHALLOW_FILE", "GIT_REPLACE_REF_BASE"):
        env.pop(key, None)
    env.update(GIT_NO_REPLACE_OBJECTS="1", GIT_GRAFT_FILE=os.devnull)
    return env


def _run_bounded_git(command: list[str], *, input_data: bytes | None = None,
                     output_limit: int, timeout: int, batch: bool = False) -> bytes:
    """Drain both Git pipes incrementally and abort on budget, deadline or IO failure.

    No shell, no whole-output communicate(). POSIX process-group cancellation is
    best-effort cleanup, not a sandbox or a guarantee about detached children.
    """
    stderr_limit = 4096
    streams = {'stdout': bytearray(), 'stderr': bytearray()}
    failures: list[str] = []
    stop = threading.Event()
    # Read original objects and parent links, not local replacement/graft overlays.
    proc = subprocess.Popen(command, env=original_git_env(), stdin=subprocess.PIPE if input_data is not None else subprocess.DEVNULL,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            start_new_session=(os.name == 'posix'))

    def drain(name: str, pipe, limit: int) -> None:
        try:
            while not stop.is_set():
                remaining = limit - len(streams[name])
                part = os.read(pipe.fileno(), min(65536, remaining + 1))
                if not part:
                    break
                if len(part) > remaining:
                    failures.append(name)
                    stop.set()
                    break
                streams[name].extend(part)
        except OSError:
            if not stop.is_set():
                failures.append('io')
                stop.set()

    def feed() -> None:
        try:
            assert proc.stdin is not None
            with proc.stdin:
                for start in range(0, len(input_data), 65536):
                    if stop.is_set():
                        break
                    proc.stdin.write(input_data[start:start + 65536])
                proc.stdin.flush()
        except (BrokenPipeError, OSError, ValueError):
            # The process may already have exited; its return code controls success.
            pass

    readers = [threading.Thread(target=drain, args=(name, stream, limit), daemon=True)
               for name, stream, limit in (('stdout', proc.stdout, output_limit),
                                           ('stderr', proc.stderr, stderr_limit))]
    writer = (threading.Thread(target=feed, daemon=True) if input_data is not None else None)
    for thread in readers:
        thread.start()
    if writer is not None:
        writer.start()
    deadline = time.monotonic() + timeout
    completed = False
    try:
        while True:
            if stop.is_set():
                if 'stdout' in failures:
                    raise ValueError('Git batch response exceeds source-derived budget' if batch else
                                     'Git response exceeds local bound')
                if 'stderr' in failures:
                    raise ValueError('Git stderr exceeds local bound')
                raise ValueError('Git pipe read failed')
            if time.monotonic() >= deadline:
                raise subprocess.TimeoutExpired(command, timeout)
            if proc.poll() is not None:
                for reader in readers:
                    reader.join(timeout=0.01)
                if all(not reader.is_alive() for reader in readers) and not stop.is_set():
                    break
            stop.wait(0.01)
        completed = True
    finally:
        if not completed:
            stop.set()
            if os.name == 'posix':
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            elif proc.poll() is None:
                proc.kill()
        try:
            proc.wait(timeout=2)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
        for reader in readers:
            reader.join(timeout=0.2)
        if writer is not None:
            writer.join(timeout=0.2)
        for pipe in (proc.stdout, proc.stderr):
            if pipe is not None:
                pipe.close()

    if proc.returncode:
        label = 'Git batch failed: ' if batch else 'Git operation failed: '
        raise ValueError(label + bytes(streams['stderr']).decode('utf-8', 'replace')[:240 if batch else 300])
    return bytes(streams['stdout'])


def git(repo: Path, *args: str, max_output: int = 32 * 1024 * 1024,
        timeout: int = 120) -> bytes:
    if type(timeout) is not int or not 1 <= timeout <= 120:
        raise ValueError("invalid bounded Git timeout")
    if type(max_output) is not int or not 1 <= max_output <= 256 * 1024 * 1024:
        raise ValueError("invalid bounded Git output budget")
    return _run_bounded_git(['git', '-C', str(repo), *args], output_limit=max_output, timeout=timeout)


def original_commit_parents(repo: Path, oid: str) -> list[str]:
    """Original header, not parents rewritten by a shallow traversal."""
    if not OID.fullmatch(oid.encode('ascii')):
        raise ValueError('invalid original commit identity')
    raw = git(repo, 'cat-file', 'commit', oid, max_output=8*1024*1024)
    native = hashlib.sha1 if len(oid) == 40 else hashlib.sha256
    if native(b'commit ' + str(len(raw)).encode('ascii') + b'\0' + raw).hexdigest() != oid:
        raise ValueError('Git commit content does not match object identity')
    header, sep, _ = raw.partition(b'\n\n')
    if not sep or not header.startswith(b'tree '):
        raise ValueError('invalid Git commit header')
    parents = [line[7:] for line in header.split(b'\n') if line.startswith(b'parent ')]
    if any(not OID.fullmatch(p) or len(p) != len(oid) for p in parents):
        raise ValueError('invalid original parent identity')
    return [p.decode('ascii') for p in parents]


def original_parent_available(repo: Path, oid: str) -> bool:
    if not OID.fullmatch(oid.encode('ascii')):
        raise ValueError('invalid original parent identity')
    row = _run_bounded_git(['git', '-C', str(repo), 'cat-file', '--batch-check'],
        input_data=oid.encode('ascii')+b'\n', output_limit=1024, timeout=120)
    if row == oid.encode('ascii')+b' missing\n':
        return False
    original_commit_parents(repo, oid)
    return True


def _batch(repo: Path, mode: str, ids: list[str], limit: int) -> bytes:
    if not ids:
        return b''
    if any(not OID.fullmatch(x.encode('ascii')) for x in ids):
        raise ValueError('invalid batch oid')
    return _run_bounded_git(['git', '-C', str(repo), 'cat-file', mode],
                            input_data=('\n'.join(ids)+'\n').encode('ascii'),
                            output_limit=limit, timeout=120, batch=True)


def _sizes(repo: Path, ids: list[str]) -> dict[str, int]:
    raw = _batch(repo, '--batch-check', ids, len(ids)*130+512)
    lines = raw.splitlines()
    if len(lines) != len(ids):
        raise ValueError('Git batch-check row count mismatch')
    sizes = {}
    for requested, line in zip(ids, lines):
        fields = line.split(b' ')
        if len(fields) != 3 or fields[0].decode('ascii') != requested or fields[1] != b'blob':
            raise ValueError('Git object type or identity mismatch')
        try:
            value = int(fields[2])
        except ValueError as exc:
            raise ValueError('invalid Git blob size') from exc
        if value < 0:
            raise ValueError('negative Git blob size')
        sizes[requested] = value
    return sizes


def _read_objects(repo: Path, ids: list[str], sizes: dict[str, int]) -> dict[str, bytes]:
    """Batch by measured blob sizes, not count; no unbounded whole-tree buffering."""
    result = {}
    batch = []
    budget = 0

    def flush() -> None:
        nonlocal batch, budget
        if not batch:
            return
        raw = _batch(repo, '--batch', batch, budget + len(batch)*128 + 512)
        offset = 0
        for oid in batch:
            end = raw.find(b'\n', offset)
            if end < 0:
                raise ValueError('truncated Git batch header')
            header = raw[offset:end].split(b' ')
            if len(header) != 3 or header[0] != oid.encode('ascii') or header[1] != b'blob':
                raise ValueError('Git batch identity/type mismatch')
            try:
                actual = int(header[2])
            except ValueError as exc:
                raise ValueError('invalid Git batch object length') from exc
            if actual != sizes[oid] or end + 1 + actual >= len(raw):
                raise ValueError('Git batch length mismatch')
            start = end + 1
            if raw[start+actual:start+actual+1] != b'\n':
                raise ValueError('Git batch framing mismatch')
            content = raw[start:start+actual]
            # Native object ID is independent of the batch header and SHA-256 ledger.
            native = hashlib.sha1 if len(oid) == 40 else hashlib.sha256
            if native(b'blob ' + str(actual).encode('ascii') + b'\0' + content).hexdigest() != oid:
                raise ValueError('Git blob content does not match object identity')
            result[oid] = content
            offset = start+actual+1
        if offset != len(raw):
            raise ValueError('Git batch trailing bytes')
        batch = []
        budget = 0

    for oid in ids:
        size = sizes[oid]
        if batch and budget + size > BATCH_BYTES:
            flush()
        batch.append(oid)
        budget += size
    flush()
    return result


def snapshot(repo: Path, revision: str = 'HEAD', max_blob: int = MAX_BLOB, *,
             max_total_bytes: int = MAX_SNAPSHOT_CONTENT_BYTES,
             max_objects: int = MAX_SNAPSHOT_OBJECTS) -> dict:
    repo = repo.resolve(strict=True)
    if not repo.is_dir() or not isinstance(revision, str) or not revision or revision.startswith('-') or '\0' in revision:
        raise ValueError('invalid repository or revision')
    if type(max_blob) is not int or not 1 <= max_blob <= 256 * 1024 * 1024:
        raise ValueError('invalid blob bound')
    if (type(max_total_bytes) is not int or not 1 <= max_total_bytes <= 256 * 1024 * 1024
            or type(max_objects) is not int or not 1 <= max_objects <= MAX_SNAPSHOT_OBJECTS):
        raise ValueError("invalid Git snapshot aggregate bound")
    commit = git(repo, 'rev-parse', '--verify', '--end-of-options', revision + '^{commit}').decode('ascii').strip()
    listing = git(repo, 'ls-tree', '-rz', '--full-tree', commit, max_output=256 * 1024 * 1024)
    items = []
    for raw in listing.split(b'\0'):
        if not raw:
            continue
        header, encoded_path = raw.split(b'\t', 1)
        mode, kind, oid_bytes = header.split(b' ', 2)
        path = encoded_path.decode('utf-8', 'surrogateescape')
        try:
            path.encode('utf-8', 'strict')
        except UnicodeEncodeError as exc:
            raise ValueError('non-UTF8 path unsupported') from exc
        mode, kind, oid = mode.decode(), kind.decode(), oid_bytes.decode('ascii')
        if mode not in ('120000', '160000', '100644', '100755') or (mode in ('100644', '100755') and kind != 'blob'):
            raise ValueError('unsupported Git object')
        items.append((mode, kind, oid, path))
    regular_ids = sorted({oid for mode, _, oid, _ in items if mode in ('100644', '100755')})
    # Reject before reading any blob or allocating a whole-snapshot byte map.
    # Both path count and unique blob identity count are bounded. Two distinct
    # paths sharing one Git OID do not double-charge retained blob bytes.
    if len(items) > max_objects or len(regular_ids) > max_objects:
        raise ValueError("Git snapshot object-count budget exceeded")
    sizes = _sizes(repo, regular_ids)
    content_ids = [oid for oid in regular_ids if sizes[oid] <= max_blob]
    if sum(sizes[oid] for oid in content_ids) > max_total_bytes:
        raise ValueError("aggregate Git snapshot byte budget exceeded")
    blobs = _read_objects(repo, content_ids, sizes)
    records = []
    for mode, kind, oid, path in items:
        if mode == '120000':
            state, size, digest = 'symlink_unresolved', None, None
        elif mode == '160000':
            state, size, digest = 'gitlink_unresolved', None, None
        elif sizes[oid] > max_blob:
            state, size, digest = 'blob_too_large', None, None
        else:
            data = blobs[oid]
            if len(data) != sizes[oid]:
                raise ValueError('inconsistent Git blob size')
            if data.startswith(b'version https://git-lfs.github.com/spec/v1\n'):
                state, size, digest = 'lfs_pointer_unresolved', None, None
            else:
                state, size, digest = 'observed_git_blob', sizes[oid], hashlib.sha256(data).hexdigest()
        records.append(make_record(commit=commit, path=path, git_oid=oid, mode=mode,
                                   size=size, sha256=digest, status=state))
    ledger = make_ledger(commit, records)
    validate_ledger(ledger)
    return ledger
