#!/bin/sh

# this script run the emulator on console mode.
# ON FIRST ARGUMENT, give the Smart code.
# you can give the compile argument to this script

set -e

echo $1 > /tmp/run_emulator_smart.sma

shift 1

python main.py --regroup=-1 /tmp/run_emulator_smart.sma $@

if [ -f /tmp/run_emulator_smart.hex ]; then
    echo "run_emulator_smart.hex generated"
else
    echo "run_emulator_smart.hex not generated
    Maybe an error in the compilation."
    exit 1
fi

python smart_emulator.py --console --hex-entry < /tmp/run_emulator_smart.hex
