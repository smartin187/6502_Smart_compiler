---
name: smart-6502
description: Load this skill to write, compile, run, or debug Smart code (.sma) on Apple 1 / Smarty Kit (MOS 6502), or to modify the compiler, emulator, and their tests.
---

# Smart 6502

## Overview

Smart is a very low-level programming language for Apple 1 / Smarty Kit, whose processor is a MOS 6502. It was developed by smartin187. Smart programs generally use the `.sma` extension.

This language is coded in Python. It is designed for Python `3.13`.

## Language Documentation

Before answering about the syntax or features of the language, read the `README.md` at the root of the project with `read_file`. This is the reference documentation for the language. Use it to verify information and respond in a targeted manner.

## Variable Philosophy

### Types

Smart has two types of variables:
- Simple value (encoded on 1 byte)
- Advanced value (encoded by default on 21 bytes, but can be changed)

> All advanced values are encoded on the same length (21 by default)

### Variables

Warning: in Smart, variables don't have scope like in other languages: they are **all** global. This rule also applies to function parameter names or variables for `for` loops.

## Diagnosing a Problem

When the user has a problem with Smart, examine possible causes in this order:

1. **The `.sma` program itself**: this is a fairly likely cause.
2. **The Smart compiler**: compilation bugs may exist; this is also a fairly likely cause.
3. **The emulator**: a problem on its side is very unlikely.

Don't conclude too quickly to a compiler or emulator bug without evidence. Reproduce the problem with a minimal program if possible.

## Compiler and Emulator

Smart comes with an emulator, `smart_emulator.py`. From the project root:

```bash
# Packaged versions
smart_compiler programme.sma
smart_emulator programme.sma --console

# From sources
python3 main.py programme.sma
python3 smart_emulator.py programme.sma --console
```

Replace `python3` with `python` if that's the command available on your system.

**Always use `--console` with the emulator when the agent wants to run it.** Without this flag, the emulator opens the graphical interface. Without arguments, it also opens this graphical interface.

### Compiler Flags

| Flag | Effect |
| --- | --- |
| `--bin` | Produce a binary file instead of the default hexadecimal file. |
| `--regroup=number` | Group bytes in the hexadecimal output; `-1` for no grouping. |
| `--show-lib-path` | Display library paths. |
| `--version` | Display the Smart version. |
| `--help` | Display compiler help. |
| `--show-licence` | Display the licence. |
| `--optimize` | Optimize code by computing at compile time the expressions that can be. |
| `--advanced-len=number` | Change the length of advanced values; the default value is 21 and the accepted range is 1 to 255. |
| `--entry-point=0xhex` | Set the hexadecimal entry point of the program; the default value is `0x400`. |
| `--verbose` | Display all logs, not just warnings, errors and critical messages. |
| `--show-update` | Check if a new version exists. |

### Emulator Flags

| Flag | Effect |
| --- | --- |
| `--hex-entry` | Run a hexadecimal program by entering it at the prompt. |
| `--debug` | Run the program in debug mode. |
| `--console` | Run the emulator in the console, without graphical interface. |
| `--version` | Display the Smart version. |
| `--help` | Display emulator help. |
| `--show-licence` | Display the licence. |
| `--print-all` | Display all printable characters and represent non-printable characters from 0 to 9 by superscript digits; by default, only Apple 1 printable characters are displayed. |

## Analysing Compiled Code

The compiler generates machine code in hexadecimal, or in binary with `--bin`; this second form is less readable. Analysing the compilation result is therefore less direct than reading the source Smart code.

If necessary, manually disassemble the 6502 code opcode by opcode, distinguishing opcodes, operands and addresses. You can do this "by hand" disassembly with a 6502 opcode table.

### 6502 assembler
#### ADC (ADd with Carry)
MODE           SYNTAX       HEX LEN TIM
Immediate     ADC #$44      $69  2   2
Zero Page     ADC $44       $65  2   3
Zero Page,X   ADC $44,X     $75  2   4
Absolute      ADC $4400     $6D  3   4
Absolute,X    ADC $4400,X   $7D  3   4+
Absolute,Y    ADC $4400,Y   $79  3   4+
Indirect,X    ADC ($44,X)   $61  2   6
Indirect,Y    ADC ($44),Y   $71  2   5+

#### AND (bitwise AND with accumulator)
MODE           SYNTAX       HEX LEN TIM
Immediate     AND #$44      $29  2   2
Zero Page     AND $44       $25  2   3
Zero Page,X   AND $44,X     $35  2   4
Absolute      AND $4400     $2D  3   4
Absolute,X    AND $4400,X   $3D  3   4+
Absolute,Y    AND $4400,Y   $39  3   4+
Indirect,X    AND ($44,X)   $21  2   6
Indirect,Y    AND ($44),Y   $31  2   5+

#### ASL (Arithmetic Shift Left)

MODE           SYNTAX       HEX LEN TIM
Accumulator   ASL A         $0A  1   2
Zero Page     ASL $44       $06  2   5
Zero Page,X   ASL $44,X     $16  2   6
Absolute      ASL $4400     $0E  3   6
Absolute,X    ASL $4400,X   $1E  3   7

#### BIT (test BITs)

MODE           SYNTAX       HEX LEN TIM
Zero Page     BIT $44       $24  2   3
Absolute      BIT $4400     $2C  3   4

#### BPL (Branch on PLus)

MNEMONIC                       HEX
BPL                            $10

#### BMI (Branch on MInus)

MNEMONIC                       HEX
BMI                            $30

#### BVC (Branch on oVerflow Clear)

MNEMONIC                       HEX
BVC                            $50

#### BVS (Branch on oVerflow Set)

MNEMONIC                       HEX
BVS                            $70

#### BCC (Branch on Carry Clear)

MNEMONIC                       HEX
BCC                            $90

#### BCS (Branch on Carry Set)

MNEMONIC                       HEX
BCS                            $B0

#### BNE (Branch on Not Equal)

MNEMONIC                       HEX
BNE                            $D0

#### BEQ (Branch on EQual)

MNEMONIC                       HEX
BEQ                            $F0

#### BRK (BReaK)

MODE           SYNTAX       HEX LEN TIM
Implied       BRK           $00  1   7

#### CMP (CoMPare accumulator)

MODE           SYNTAX       HEX LEN TIM
Immediate     CMP #$44      $C9  2   2
Zero Page     CMP $44       $C5  2   3
Zero Page,X   CMP $44,X     $D5  2   4
Absolute      CMP $4400     $CD  3   4
Absolute,X    CMP $4400,X   $DD  3   4+
Absolute,Y    CMP $4400,Y   $D9  3   4+
Indirect,X    CMP ($44,X)   $C1  2   6
Indirect,Y    CMP ($44),Y   $D1  2   5+

#### CPX (ComPare X register)

MODE           SYNTAX       HEX LEN TIM
Immediate     CPX #$44      $E0  2   2
Zero Page     CPX $44       $E4  2   3
Absolute      CPX $4400     $EC  3   4

#### CPY (ComPare Y register)

MODE           SYNTAX       HEX LEN TIM
Immediate     CPY #$44      $C0  2   2
Zero Page     CPY $44       $C4  2   3
Absolute      CPY $4400     $CC  3   4

#### DEC (DECrement memory)

MODE           SYNTAX       HEX LEN TIM
Zero Page     DEC $44       $C6  2   5
Zero Page,X   DEC $44,X     $D6  2   6
Absolute      DEC $4400     $CE  3   6
Absolute,X    DEC $4400,X   $DE  3   7

#### EOR (bitwise Exclusive OR)

MODE           SYNTAX       HEX LEN TIM
Immediate     EOR #$44      $49  2   2
Zero Page     EOR $44       $45  2   3
Zero Page,X   EOR $44,X     $55  2   4
Absolute      EOR $4400     $4D  3   4
Absolute,X    EOR $4400,X   $5D  3   4+
Absolute,Y    EOR $4400,Y   $59  3   4+
Indirect,X    EOR ($44,X)   $41  2   6
Indirect,Y    EOR ($44),Y   $51  2   5+

#### CLC (CLear Carry)

MNEMONIC                       HEX
CLC                            $18

#### SEC (SEt Carry)

MNEMONIC                       HEX
SEC                            $38

#### CLI (CLear Interrupt)

MNEMONIC                       HEX
CLI                            $58

#### SEI (SEt Interrupt)

MNEMONIC                       HEX
SEI                            $78

#### CLV (CLear oVerflow)

MNEMONIC                       HEX
CLV                            $B8

#### CLD (CLear Decimal)

MNEMONIC                       HEX
CLD                            $D8

#### SED (SEt Decimal)

MNEMONIC                       HEX
SED                            $F8

#### INC (INCrement memory)

MODE           SYNTAX       HEX LEN TIM
Zero Page     INC $44       $E6  2   5
Zero Page,X   INC $44,X     $F6  2   6
Absolute      INC $4400     $EE  3   6
Absolute,X    INC $4400,X   $FE  3   7

#### JMP (JuMP)

MODE           SYNTAX       HEX LEN TIM
Absolute      JMP $5597     $4C  3   3
Indirect      JMP ($5597)   $6C  3   5

#### JSR (Jump to SubRoutine)

MODE           SYNTAX       HEX LEN TIM
Absolute      JSR $5597     $20  3   6

#### LDA (LoaD Accumulator)

MODE           SYNTAX       HEX LEN TIM
Immediate     LDA #$44      $A9  2   2
Zero Page     LDA $44       $A5  2   3
Zero Page,X   LDA $44,X     $B5  2   4
Absolute      LDA $4400     $AD  3   4
Absolute,X    LDA $4400,X   $BD  3   4+
Absolute,Y    LDA $4400,Y   $B9  3   4+
Indirect,X    LDA ($44,X)   $A1  2   6
Indirect,Y    LDA ($44),Y   $B1  2   5+

#### LDX (LoaD X register)

MODE           SYNTAX       HEX LEN TIM
Immediate     LDX #$44      $A2  2   2
Zero Page     LDX $44       $A6  2   3
Zero Page,Y   LDX $44,Y     $B6  2   4
Absolute      LDX $4400     $AE  3   4
Absolute,Y    LDX $4400,Y   $BE  3   4+

#### LDY (LoaD Y register)

MODE           SYNTAX       HEX LEN TIM
Immediate     LDY #$44      $A0  2   2
Zero Page     LDY $44       $A4  2   3
Zero Page,X   LDY $44,X     $B4  2   4
Absolute      LDY $4400     $AC  3   4
Absolute,X    LDY $4400,X   $BC  3   4+

#### LSR (Logical Shift Right)

MODE           SYNTAX       HEX LEN TIM
Accumulator   LSR A         $4A  1   2
Zero Page     LSR $44       $46  2   5
Zero Page,X   LSR $44,X     $56  2   6
Absolute      LSR $4400     $4E  3   6
Absolute,X    LSR $4400,X   $5E  3   7

#### NOP (No OPeration)

MODE           SYNTAX       HEX LEN TIM
Implied       NOP           $EA  1   2

#### ORA (bitwise OR with Accumulator)

MODE           SYNTAX       HEX LEN TIM
Immediate     ORA #$44      $09  2   2
Zero Page     ORA $44       $05  2   3
Zero Page,X   ORA $44,X     $15  2   4
Absolute      ORA $4400     $0D  3   4
Absolute,X    ORA $4400,X   $1D  3   4+
Absolute,Y    ORA $4400,Y   $19  3   4+
Indirect,X    ORA ($44,X)   $01  2   6
Indirect,Y    ORA ($44),Y   $11  2   5+

#### TAX (Transfer A to X)

MNEMONIC                 HEX
TAX                      $AA

#### TXA (Transfer X to A)

MNEMONIC                 HEX
TXA                      $8A

#### DEX (DEcrement X)

MNEMONIC                 HEX
DEX                      $CA

#### INX (INcrement X)

MNEMONIC                 HEX
INX                      $E8

#### TAY (Transfer A to Y)

MNEMONIC                 HEX
TAY                      $A8

#### TYA (Transfer Y to A)

MNEMONIC                 HEX
TYA                      $98

#### DEY (DEcrement Y)

MNEMONIC                 HEX
DEY                      $88

#### INY (INcrement Y)

MNEMONIC                 HEX
INY                      $C8

#### ROL (ROtate Left)

MODE           SYNTAX       HEX LEN TIM
Accumulator   ROL A         $2A  1   2
Zero Page     ROL $44       $26  2   5
Zero Page,X   ROL $44,X     $36  2   6
Absolute      ROL $4400     $2E  3   6
Absolute,X    ROL $4400,X   $3E  3   7

#### ROR (ROtate Right)

MODE           SYNTAX       HEX LEN TIM
Accumulator   ROR A         $6A  1   2
Zero Page     ROR $44       $66  2   5
Zero Page,X   ROR $44,X     $76  2   6
Absolute      ROR $4400     $6E  3   6
Absolute,X    ROR $4400,X   $7E  3   7

#### RTI (ReTurn from Interrupt)

MODE           SYNTAX       HEX LEN TIM
Implied       RTI           $40  1   6

#### RTS (ReTurn from Subroutine)

MODE           SYNTAX       HEX LEN TIM
Implied       RTS           $60  1   6

#### SBC (SuBtract with Carry)

MODE           SYNTAX       HEX LEN TIM
Immediate     SBC #$44      $E9  2   2
Zero Page     SBC $44       $E5  2   3
Zero Page,X   SBC $44,X     $F5  2   4
Absolute      SBC $4400     $ED  3   4
Absolute,X    SBC $4400,X   $FD  3   4+
Absolute,Y    SBC $4400,Y   $F9  3   4+
Indirect,X    SBC ($44,X)   $E1  2   6
Indirect,Y    SBC ($44),Y   $F1  2   5+

#### STA (STore Accumulator)

MODE           SYNTAX       HEX LEN TIM
Zero Page     STA $44       $85  2   3
Zero Page,X   STA $44,X     $95  2   4
Absolute      STA $4400     $8D  3   4
Absolute,X    STA $4400,X   $9D  3   5
Absolute,Y    STA $4400,Y   $99  3   5
Indirect,X    STA ($44,X)   $81  2   6
Indirect,Y    STA ($44),Y   $91  2   6

#### TXS (Transfer X to Stack ptr)

MNEMONIC                        HEX TIM
TXS                             $9A  2

#### TSX (Transfer Stack ptr to X)

MNEMONIC                        HEX TIM
TSX                             $BA  2

#### PHA (PusH Accumulator)

MNEMONIC                        HEX TIM
PHA                             $48  3

#### PLA (PuLl Accumulator)

MNEMONIC                        HEX TIM
PLA                             $68  4

#### PHP (PusH Processor status)

MNEMONIC                        HEX TIM
PHP                             $08  3

#### PLP (PuLl Processor status)

MNEMONIC                        HEX TIM
PLP                             $28  4

#### STX (STore X register)

MODE           SYNTAX       HEX LEN TIM
Zero Page     STX $44       $86  2   3
Zero Page,Y   STX $44,Y     $96  2   4
Absolute      STX $4400     $8E  3   4

#### STY (STore Y register)

MODE           SYNTAX       HEX LEN TIM
Zero Page     STY $44       $84  2   3
Zero Page,X   STY $44,X     $94  2   4
Absolute      STY $4400     $8C  3   4

## Utility Scripts

The scripts are in `scripts/` next to this `SKILL.md` (`skill/scripts/` in the repository). They are designed for Linux, but should also work under Git Bash on Windows. The agent is not required to use them: it can call the commands directly or draw inspiration from them.

### `run_test.sh`

`run_test.sh` runs `test.py` and automatically answers `y` to `y/n` validations. This is the script to prefer for the agent, as it avoids interactive prompts.

From the root of the `smartykit_compiler` project, in this repository:

```bash
sh skill/scripts/run_test.sh
```

Adapt this path if the skill has been copied to another folder. The script calls `python test.py`: therefore launch it from the project root.

### `run_emulator.sh`

`run_emulator.sh` compiles then runs Smart code in the emulator in console mode. **The first argument must be the Smart code directly, and not the path to a `.sma` file.** Put the code in quotes to preserve spaces and syntax. Subsequent arguments are passed to the compiler.

```bash
sh skill/scripts/run_emulator.sh 'print: "HELLO";'
# With compiler options:
sh skill/scripts/run_emulator.sh 'print: "HELLO";' --optimize
```

The script uses temporary files in `/tmp` and the commands `python main.py` and `python smart_emulator.py` from the project root.

## Automatic Tests with `test.py`

The `test.py` program runs the automatic test suite. For the agent, prefer `run_test.sh`, which automatically validates responses (see the Utility Scripts section). You have the right to use `test.py` directly, but it is not required: the user often runs the automatic test themselves at the end.

If you use this suite, follow this procedure:

1. **Before any modification**, run `run_test.sh` from the project root and note the tests that are already in error. Some tests may be defective before your changes. This initial run serves as a reference to know if your modifications break the compiler or introduce new errors.
2. Re-run `run_test.sh` after modifications and compare the results with the initial reference. The percentage of successful tests is displayed at the end.
3. If you use `test.py` directly instead of `run_test.sh`, the suite may ask for a `y/n` validation (`Continue test ? (y/n)`). You must be able to answer these validations. Prepare a text file containing one `y` or `n` response per line, then redirect it to the program, for example:

   ```bash
   python3 test.py < responses.txt
   ```

   Adapt the redirection to your shell if necessary, and don't let the suite block on an interactive prompt.

### Libraries and tests

Library tests use the installed library paths, and not only the repository's `smart_lib` folder:

- Linux: `/usr/lib/Smart-SmartyKit/smart_lib/` and `/usr/lib/Smart-SmartyKit/global_lib/`;
- Windows: `%LOCALAPPDATA%\Smart-SmartyKit\lib\smart_lib\` and `%LOCALAPPDATA%\Smart-SmartyKit\lib\global_lib\`.

If you modify the repository's `smart_lib` folder, you must copy the modified files to the library folder for the tests to use them. Without this copy, modifying `smart_lib` in the repository does not change the results of library tests. You can use `smart_compiler --show-lib-path` to display the configured paths.

## Python Code Formatting

The compiler, emulator, and test program (`test.py`) are written in Python. Respect this formatting when you modify the code:
- Strings:
  - Double quote `""` for strings and docstrings, except:
    - For strings inside f-strings
    - For strings containing a double quote `"`
- Indentation: 4 spaces
