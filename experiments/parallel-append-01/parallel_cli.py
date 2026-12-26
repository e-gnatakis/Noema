"""Explicit local prior-bound branch creation and merge; no implicit network or source reads."""
import argparse
import json
import sys
from parallel_append import (BranchError, MAX_BRANCHES, MAX_TRANSCRIPT, MAX_PACKET_BYTES,
                             MAX_BUNDLE_BYTES, prepare, merge, _prior)


def _read(stream, limit, over):
    raw = stream.read(limit + 2)
    if raw.endswith(b'\n'):
        raw = raw[:-1]
    if len(raw) > limit:
        raise BranchError(over)
    try:
        return raw.decode('utf-8')
    except UnicodeError:
        raise BranchError('BAD_PACKET') from None


def _file(path, limit, over):
    try:
        with open(path, 'rb') as stream:
            return _read(stream, limit, over)
    except OSError:
        raise BranchError('BAD_PACKET') from None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    pack = sub.add_parser('prepare')
    pack.add_argument('--prior-file', required=True)
    pack.add_argument('--branch-id', required=True)
    pack.add_argument('--speaker', required=True)
    combine = sub.add_parser('merge')
    combine.add_argument('--prior-file', required=True)
    combine.add_argument('--packet-file', action='append', required=True)
    args = parser.parse_args()
    try:
        prior = _file(args.prior_file, MAX_TRANSCRIPT, 'BAD_PRIOR')
        # Reject invalid prior before opening any selected branch file.
        _prior(prior)
        if args.command == 'prepare':
            append = _read(sys.stdin.buffer, MAX_TRANSCRIPT, 'LIMIT')
            out = prepare(prior, args.branch_id, args.speaker, append)
        else:
            if len(args.packet_file) > MAX_BRANCHES:
                raise BranchError('LIMIT')
            packets = []
            size = 0
            for path in args.packet_file:
                packet = _file(path, MAX_PACKET_BYTES, 'LIMIT')
                size += len(packet.encode('utf-8'))
                if size > MAX_BUNDLE_BYTES:
                    raise BranchError('LIMIT')
                packets.append(packet)
            out = json.dumps(merge(prior, packets), ensure_ascii=False, separators=(',', ':'))
        sys.stdout.buffer.write((out + '\n').encode('utf-8'))
        return 0
    except BranchError as error:
        print(error.code, file=sys.stderr)
        return 2
    except (OSError, UnicodeError):
        print('BAD_PACKET', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
