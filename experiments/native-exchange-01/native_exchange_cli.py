"""Local explicit native exchange CLI; no network or automatic fallback."""
import argparse
import sys
import native_exchange as p

class Parser(argparse.ArgumentParser):
    def error(self,message):raise p.ExchangeError('BAD_NATIVE')
def bounded_file(path,limit,code):
    try:
        with open(path,'rb')as f:raw=f.read(limit+1)
    except (OSError,ValueError,TypeError):raise p.ExchangeError(code)from None
    p.require(len(raw)<=limit,code);return raw
def native_input():
    raw=sys.stdin.buffer.read(p.MAX_TRANSCRIPT+2)
    if raw.endswith(b'\n'):raw=raw[:-1]
    p.require(len(raw)<=p.MAX_TRANSCRIPT,'BAD_NATIVE')
    try:return raw.decode('utf-8')
    except UnicodeError:raise p.ExchangeError('BAD_NATIVE')from None
def main(argv=None):
    parser=Parser(description=__doc__);parser.add_argument('command',choices=('inspect','prepare','accept','replay'));parser.add_argument('--capabilities-file');parser.add_argument('--target-profile');parser.add_argument('--receipt-file')
    try:
        a=parser.parse_args(argv);raw=native_input();checked=p.inspect(raw)
        if a.command=='inspect':
            p.require(a.capabilities_file is None,'BAD_CAPABILITIES');p.require(a.target_profile is None,'BAD_TARGET');p.require(a.receipt_file is None,'RECEIPT_MISMATCH');out=checked
        else:
            p.require(a.capabilities_file is not None,'BAD_CAPABILITIES');cap=bounded_file(a.capabilities_file,p.MAX_CAPABILITIES,'BAD_CAPABILITIES')
            p._caps(cap)
            if a.command=='accept':
                p.require(a.target_profile is None,'BAD_TARGET');p.require(a.receipt_file is None,'RECEIPT_MISMATCH');out=p.accept(raw,cap)
            elif a.command=='prepare':
                p.require(a.receipt_file is None,'RECEIPT_MISMATCH');out=p.prepare(raw,cap,a.target_profile)
            else:
                # Prepare validates source, capability, explicit target and projection before selected receipt file.
                p.prepare(raw,cap,a.target_profile)
                p.require(a.receipt_file is not None,'RECEIPT_MISMATCH');receipt=bounded_file(a.receipt_file,p.MAX_RECEIPT,'RECEIPT_MISMATCH');out=p.replay(raw,cap,a.target_profile,receipt)
        sys.stdout.buffer.write(p.canonical(out).encode('ascii')+b'\n');return 0
    except p.ExchangeError as e:
        print(e.code,file=sys.stderr);return 2
if __name__=='__main__':raise SystemExit(main())
