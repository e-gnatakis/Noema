"""Local bounded explicit row schema pack/expand."""
import argparse
import sys
from row_schema import MAX_TRANSCRIPT,MAX_SCHEMA_BYTES,MAX_BUNDLE_BYTES,pack,expand,_prior,_schema

def read_transport(stream,limit):
    raw=stream.read(limit+2)
    if raw.endswith(b'\n'):raw=raw[:-1]
    if len(raw)>limit:raise ValueError('input size')
    return raw.decode('utf-8')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('command',choices=('pack','expand'));p.add_argument('--prior-file',required=True);p.add_argument('--schema-file',required=True);a=p.parse_args()
    try:
        with open(a.prior_file,'rb')as f:prior=read_transport(f,MAX_TRANSCRIPT)
        _prior(prior)
        with open(a.schema_file,'rb')as f:schema=read_transport(f,MAX_SCHEMA_BYTES)
        _schema(schema)
        if a.command=='pack':out=pack(prior,schema,read_transport(sys.stdin.buffer,MAX_TRANSCRIPT))
        else:out=expand(prior,schema,read_transport(sys.stdin.buffer,MAX_BUNDLE_BYTES))
        sys.stdout.buffer.write((out+'\n').encode('utf-8'));return 0
    except (OSError,ValueError,TypeError,UnicodeError,OverflowError,RecursionError):
        print('Invalid or incompatible row schema input',file=sys.stderr);return 2
if __name__=='__main__':raise SystemExit(main())
