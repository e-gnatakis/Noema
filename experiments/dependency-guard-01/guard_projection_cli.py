"""Produce or locally replay compact guard decisions; no source URL is opened."""
import argparse,json,sys
from guard import MAX_TRANSCRIPT
from guard_projection import MAX_PROJECTION_BYTES,project,replay

def read_line_transport(stream,limit):
    raw=stream.read(limit+2)
    if raw.endswith(b'\n'):raw=raw[:-1]
    if len(raw)>limit:raise ValueError('input size')
    return raw.decode('utf-8')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    commands=parser.add_subparsers(dest='command',required=True)
    commands.add_parser('project')
    check=commands.add_parser('replay');check.add_argument('--projection-file',required=True)
    args=parser.parse_args()
    try:
        raw=read_line_transport(sys.stdin.buffer,MAX_TRANSCRIPT)
        if args.command=='project':print(project(raw))
        else:
            with open(args.projection_file,'rb')as f:wire=read_line_transport(f,MAX_PROJECTION_BYTES)
            print(json.dumps(replay(raw,wire),ensure_ascii=True,separators=(',',':')))
        return 0
    except (OSError,ValueError,TypeError,UnicodeError,OverflowError,RecursionError):
        print('Invalid or incompatible dependency guard projection input',file=sys.stderr);return 2
if __name__=='__main__':raise SystemExit(main())
