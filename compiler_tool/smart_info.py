# -*- coding: utf-8 -*-

"""
Has the version of Smart and the help.
"""
import sys
from compiler_tool.color_tool import Colors

FROZEN = getattr(sys, 'frozen', False)  # if the programme is compiled by PyInstaller

SMART_VERSION = "v0.4.0"

ONE_LINUX = sys.platform == "linux"

EXECUTABLE = {
    "compiler":"smart_compiler" if ONE_LINUX else "smart_compiler.exe",
    "emulator":"smart_emulator" if ONE_LINUX else "smart_emulator.exe"
}

LICENCE = {
    "licence":"Apache License 2.0",
    "text":"""Copyright (c) 2026 smartin187

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License."""
}

GIT_HUB_LINK = "https://github.com/smartin187/6502_Smart_compiler"

COMPILE_EXE = EXECUTABLE["compiler"] if FROZEN else "python3 main.py"
EMULATOR_EXE = EXECUTABLE["emulator"] if FROZEN else "python3 smart_emulator.py"

SMART_HELP = {
    "smart_compiler":f"""\t\t{Colors.BG_BLUE}Welcome to Smart {SMART_VERSION}{Colors.RESET}

{Colors.BG_CYAN}Help:{Colors.RESET}
\tCompile your programme: {Colors.MAGENTA}{COMPILE_EXE} your_programme.sma{Colors.RESET}

{Colors.BG_CYAN}FLAGS:{Colors.RESET}
\t{Colors.MAGENTA}--bin{Colors.RESET}\t\t\tGet a binary file (default is hex file)
\t{Colors.MAGENTA}--regroup=number{Colors.RESET}\tRegroup bytes in the output file (for hex file)\t{Colors.YELLOW}Set -1 for no regroup.{Colors.RESET}
\t{Colors.MAGENTA}--show-lib-path{Colors.RESET}\t\tShow the library path
\t{Colors.MAGENTA}--version{Colors.RESET}\t\tGet version of Smart
\t{Colors.MAGENTA}--help{Colors.RESET}\t\t\tGet help of Smart Compiler
\t{Colors.MAGENTA}--show-licence{Colors.RESET}\t\tGet the licence of Smart
\t{Colors.MAGENTA}--optimize{Colors.RESET}\t\tOptimize the binary (find expression who can be computed at compiletime)
\t{Colors.MAGENTA}--advanced-len=number{Colors.RESET}\tChange the length of advanced value (default is 21)
\t{Colors.MAGENTA}--entry-point=0xhex{Colors.RESET}\tSet the entry point (on hexadecimal) of the programme (default is 0x400)
\t{Colors.MAGENTA}--verbose{Colors.RESET}\t\tShow all log, else print only WARNING ERROR and CRITICAL log
\t{Colors.MAGENTA}--show-update{Colors.RESET}\t\tCheck for updates

{Colors.BG_CYAN}GitHub:{Colors.RESET} {GIT_HUB_LINK}

See also the Smart Emulator: {Colors.MAGENTA}{EMULATOR_EXE} --help{Colors.RESET}

""",
    "smart_emulator":f"""\t\t{Colors.BG_BLUE}Welcome to Smart Emulator {SMART_VERSION}{Colors.RESET}
You can run and debug your programme with emulator.

{Colors.BG_CYAN}Help:{Colors.RESET}
\tOpen emulator (with a graphical interface): {Colors.MAGENTA}{EMULATOR_EXE}{Colors.RESET}\t\t{Colors.YELLOW}With GUI, you can open a hex file ({Colors.BOLD}compiled Smart recommended{Colors.RESET}{Colors.YELLOW}).{Colors.RESET}
\tRun your programme: {Colors.MAGENTA}{EMULATOR_EXE} your_programme.sma{Colors.RESET}

{Colors.BG_CYAN}FLAGS:{Colors.RESET}
\t{Colors.MAGENTA}--hex-entry{Colors.RESET}\tRun hex programme, you will write your hex on the entry
\t{Colors.MAGENTA}--debug{Colors.RESET}\t\tRun programme on debug mode
\t{Colors.MAGENTA}--console{Colors.RESET}\tRun the emulator on console (no GUI)
\t{Colors.MAGENTA}--version{Colors.RESET}\tGet version of Smart
\t{Colors.MAGENTA}--help{Colors.RESET}\t\tGet help of Smart Emulator
\t{Colors.MAGENTA}--show-licence{Colors.RESET}\tGet the licence of Smart
\t{Colors.MAGENTA}--print-all{Colors.RESET}\tShow all character printable and the 0 to 9 unprintable character as ⁰¹²³⁴⁵⁶⁷⁸⁹. Default is to show only the printable character of Apple 1

{Colors.BG_CYAN}GitHub:{Colors.RESET} {GIT_HUB_LINK}

See also the Smart Compiler: {Colors.MAGENTA}{COMPILE_EXE} --help{Colors.RESET}

    """
}


