#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cat > "$tmp/test.c" <<'C'
#include <assert.h>
#include "Nx809jBlockIoPolicy.h"
int main(void) {
  assert(!GblAllowAbsentReserve(0,0));
  assert(!GblAllowAbsentReserve(0,1));
  assert(GblAllowAbsentReserve(1,0));
  assert(!GblAllowAbsentReserve(1,1));
  assert(!GblAllowAbsentReserve(1,2));
  assert(!GblBlockIoComplete(0,0,0));
  assert(GblBlockIoComplete(0,1,0));
  assert(!GblBlockIoComplete(1,0,0));
  assert(!GblBlockIoComplete(1,1,0));
  assert(GblBlockIoComplete(1,1,1));
  assert(GblBlockIoComplete(1,2,1));
  return 0;
}
C
"${CC:-cc}" -std=c11 -Wall -Wextra -Werror -I GblChainloadPkg/Library/ProtocolHookLib "$tmp/test.c" -o "$tmp/test"
"$tmp/test"
echo "PASS: 11 NX809J BlockIo policy assertions"
