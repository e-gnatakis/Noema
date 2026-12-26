"""Local bounded lossless claim grouping and native expansion."""
import argparse
import sys
from claim_group import MAX_TRANSCRIPT,MAX_GROUP_BYTES,pack,expand,_prior


def read_transport(stream,limit):
    raw=stream.read(limit+2)
    if raw.endswith(b'\n'):raw=raw[:-1]
    if len(raw)>limit:raise ValueError('input size')
    return raw.decode('utf-8')


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('command',choices=('pack','expand'));p.add_argument('--prior-file',required=True);a=p.parse_args()
    try:
        with open(a.prior_file,'rb')as f:prior=read_transport(f,MAX_TRANSCRIPT)
        _prior(prior)
        if a.command=='pack':out=pack(prior,read_transport(sys.stdin.buffer,MAX_TRANSCRIPT))
        else:out=expand(prior,read_transport(sys.stdin.buffer,MAX_GROUP_BYTES))
        sys.stdout.buffer.write((out+'\n').encode('utf-8'));return 0
    except (OSError,ValueError,TypeError,UnicodeError,OverflowError,RecursionError):
        print('Invalid or incompatible claim group input',file=sys.stderr);return 2
if __name__=='__main__':raise SystemExit(main())
