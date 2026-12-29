#!/bin/bash
# usage: ./suite.sh A|B|C [T1 T2 T3]
#  A = baseline: every model, cold, independent
#  B = relay: haiku cold -> sonnet (haiku's notes) -> opus (sonnet's notes)
#  C = warm: every model reruns with its own cold notes (run A first)
set -euo pipefail
cd "$(dirname "$0")"
P=${1:?A|B|C}; shift || true; TESTS=${*:-T1 T2 T3}
last(){ cat runs/.last; }
for T in $TESTS; do
  case "$P" in
    A) for m in haiku sonnet opus; do ./run.sh $T cold $m; done;;
    C) for m in haiku sonnet opus; do ./run.sh $T warm $m; done;;
    B) ./run.sh $T cold haiku;  S=notes/$(last).md
       NOTES_SEED=$S ./run.sh $T chain sonnet; S=notes/$(last).md
       NOTES_SEED=$S ./run.sh $T chain opus;;
    *) echo "phase must be A, B or C"; exit 1;;
  esac
done
echo "suite $P done. results: results.csv"
