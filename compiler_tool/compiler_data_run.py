# -*- coding: utf-8 -*-

"""
Has data during the compilation.
Has constants for the address.

Has:
- warning_endline: tuple to know if there is a warning if a line does not end with ';'.
- the number of addresses reserved for str values.
"""
import logging

from compiler_tool import color_tool

# constent -------------------------------

SYS_ADRESS = {
    "main_thread_ptr_1": "00 00", # the pointer of main thread operation (used only in threading mode).
    "main_thread_ptr_2": "01 00", # the second byte of ptr
    "MathOP":"02 00 ",
    "SaveAToIndex":"03 00 ",   # SaveAToIndex starts at 0x04 00
    "second_thread_ptr_1": "19 00", # the pointer of second thread operation (used only in thread mode).
    "second_thread_ptr_2": "1A 00", # the second byte of ptr
    "SaveStr": "1B 00",       # SaveStr starts at 0x1B 00 and have the length of advanced value (--advanced-len=...)
    "SaveStrCMP": None        # this value is set by set_advanced_value_len()
}

# The last address of Smart system:
max_sys_address = None # It is set by set_advanced_value_len()

SMART_ERRORS = {     # the error codes for Smart
    "Index out of range": "I",
    "Division by zero": "/"
}

# placeholder with double space
SMART_PLACEHOLDER = (
    "!  smart_input",
    "!  smart_runtime_error",
    "!  smart_error_try"
)

BASE_ALLOW_CHAR = "!\"#$%'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_ "   # the allowed chars without \n and \r

ALLOW_CHAR = BASE_ALLOW_CHAR + "\n\r"

MAX_VARIABLE_CREATED = 256#256*2  # the maximum number of bytes for variables.

START_ADRESS_VAR = 0x300#0x200

OPERATOR = ("+", "-", "*", "/", "==", "!=", ">", "<", "<=", ">=")

PROGRESS_BAR_LEN = 25   # the length of the progress bar during compilation. Do not set a large value
PROGRESS_BAR_CHAR = {
    "completed":f"{color_tool.Colors.BG_GREEN} {color_tool.Colors.RESET}",
    "not_completed":" "
}

class EscapeChar:
    """The escape characters for str and char values."""
    ESCAPE_CHAR = {"\\r":"\r", "\\\"":"\"", "\\'":"'"}        # the escape characters for str and char (\r...)
    DOUBLE_SLASH = "\\\\"
    PLACE_HOLDER_SLASH = "`smart_double_slash"                  # set ` because this character is not used in str / char value.

class FunctionAdvancedNumber:
    """The name of function for the advanced number operator (l+, l_)."""
    LONG_OPERATOR = {"add": "l+", "sub": "l_"}
    LONG_INT_SIGNED = {"l+": "add_long_int", "l_": "sub_long_int"}

# base value -------------------------------

_WARNING_ENDLINE = (False, )     # if a line does not end by ; } or // in the line or the last line
# format: [0]: warning end line ; [1] : line of error ; [2]: module of error ('*' if main module)

_NOT_USED_RAM = 0    # the number of unused RAM bytes for str values

_NEED_ERROR = False   # if a runtime error is needed

_DOUBLE_SPACE_ERROR = False # if a double space in the code is detected.

_NOT_USED_CALL_ELSE = 0

_DEBUG_MAX = False  # if debug is True, the running line is printed in the binary.

_NOT_USED_FOR = 0

_NEED_INPUT = False

_PROGRESS_BAR_ADVENCEMENT = 0 # for the log of compiler, the progress bar

_DEFINE = {}

_OPTIMIZE_MODE = False

_ADVANCED_VALUE_LEN = 21

_PLUGIN_INT = False

# -------------------------------

def set_advanced_value_len(value:int=_ADVANCED_VALUE_LEN) -> None:
    """Set the size of advanced value."""
    global advanced_value_len, hex_advanced_value_len, max_sys_address
    advanced_value_len = value
    hex_advanced_value_len = hex(advanced_value_len)[2:].upper().zfill(2)

    # For the address on Smart system:
    address_SaveStrCmp = hex(0x1B + advanced_value_len)[2:].upper().zfill(4)
    SYS_ADRESS["SaveStrCMP"] = f"{address_SaveStrCmp[2:]} {address_SaveStrCmp[:2]}"
    max_sys_address = 0x1B + 2 * advanced_value_len

    if max_sys_address > 0xFF:  # the Smart system overflow on the stack
        logging.error("Not implemented: the advanced value are too long for be stored on the Smart system. Risk of overflow.\nPlease reduce the advanced value length, or wait the new version of Smart.")
        input("Press Enter to continue...")


    # For set the compiletime define ADVANCED_LEN:
    define["ADVANCED_LEN"] = str(advanced_value_len)

def reset_data() -> None:
    """Reset the data.
    Used for test.py (because tests are run one after the other)."""
    global warning_endline, not_used_ram, need_error, double_space_error, not_used_call_else, debug_max, not_used_for, need_input, progresse_bar_advencement, define, optimize_mode, plugin_int
    warning_endline = _WARNING_ENDLINE
    not_used_ram = _NOT_USED_RAM
    need_error = _NEED_ERROR
    double_space_error = _DOUBLE_SPACE_ERROR
    not_used_call_else = _NOT_USED_CALL_ELSE
    debug_max = _DEBUG_MAX
    not_used_for = _NOT_USED_FOR
    need_input = _NEED_INPUT
    progresse_bar_advencement = _PROGRESS_BAR_ADVENCEMENT
    optimize_mode = _OPTIMIZE_MODE
    plugin_int = _PLUGIN_INT


    # reset value of compiletime keyword
    define = dict(_DEFINE)

    set_advanced_value_len()    # carful: need to reset befor the define and new the advanced value lenght


# variable -------------------------------

warning_endline = _WARNING_ENDLINE

not_used_call_else = _NOT_USED_CALL_ELSE

not_used_ram = _NOT_USED_RAM

not_used_for = _NOT_USED_FOR

need_error = _NEED_ERROR

double_space_error = _DOUBLE_SPACE_ERROR

debug_max = _DEBUG_MAX

need_input = _NEED_INPUT

progresse_bar_advencement = _PROGRESS_BAR_ADVENCEMENT

define = dict(_DEFINE)

optimize_mode = _OPTIMIZE_MODE

advanced_value_len = _ADVANCED_VALUE_LEN
hex_advanced_value_len = hex(advanced_value_len)[2:].upper().zfill(2)
set_advanced_value_len()

plugin_int = _PLUGIN_INT
