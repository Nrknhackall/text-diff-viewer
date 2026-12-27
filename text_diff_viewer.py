"""Generate unified diffs for two local UTF-8 text files."""
from __future__ import annotations
import argparse
import difflib
import os
from pathlib import Path
import sys
import tempfile

MAX_CONTEXT=1000

def make_diff(before:str,after:str,fromfile:str="before",tofile:str="after",context:int=3)->str:
    if not isinstance(context,int) or not 0<=context<=MAX_CONTEXT: raise ValueError(f"context must be between 0 and {MAX_CONTEXT}")
    return "".join(difflib.unified_diff(before.splitlines(keepends=True),after.splitlines(keepends=True),fromfile=fromfile,tofile=tofile,n=context))

def compare_files(before:Path,after:Path,output:Path|None=None,context:int=3)->str:
    left,right=before.resolve(),after.resolve()
    if output is not None and output.resolve() in (left,right): raise ValueError("output must not overwrite either input")
    try:
        with before.open("r", encoding="utf-8-sig", newline="") as stream: a=stream.read()
        with after.open("r", encoding="utf-8-sig", newline="") as stream: b=stream.read()
    except UnicodeError as exc: raise ValueError("both inputs must be UTF-8 text") from exc
    result=make_diff(a,b,before.name,after.name,context)
    if output is not None:
        output.parent.mkdir(parents=True,exist_ok=True)
        fd,temp=tempfile.mkstemp(prefix=output.name+".",suffix=".tmp",dir=output.parent)
        try:
            with os.fdopen(fd,"w",encoding="utf-8",newline="\n") as stream: stream.write(result)
            os.replace(temp,output)
        finally:
            if os.path.exists(temp): os.unlink(temp)
    return result

def main():
    parser=argparse.ArgumentParser(description="Show line changes between two UTF-8 files.")
    parser.add_argument("before",type=Path); parser.add_argument("after",type=Path); parser.add_argument("--context",type=int,default=3); parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    try: result=compare_files(args.before,args.after,args.output,args.context)
    except (OSError,ValueError) as exc: print(f"error: {exc}",file=sys.stderr); return 2
    if args.output is None: sys.stdout.write(result)
    return 1 if result else 0

if __name__=="__main__": raise SystemExit(main())
