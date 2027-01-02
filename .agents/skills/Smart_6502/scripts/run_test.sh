#!/bin/sh

set -e

yes y | head -n 1000 > /tmp/auto_valide_test.txt

python test.py < /tmp/auto_valide_test.txt

rm /tmp/auto_valide_test.txt

echo "End of test"
