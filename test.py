# -*- coding: utf-8 -*-
"""
This programme is for test all functionalities of smart.
"""
import os
import traceback
import sys
import logging
from pathlib import Path

from compiler_tool.import_tool import PATH_LIB
from compiler_tool.string_tool import SMART_KEYWORD
from compiler_tool.smart_info import SMART_VERSION
from compiler_tool.compiler_data_run import START_ADRESS_VAR

def config_log() -> None:
    """Set the logging.basicConfig"""
    if "--compile-debug" in sys.argv:
        sys.argv.remove("--compile-debug")

        logging.basicConfig(
            format="SmartCompiler %(levelname)s: %(message)s",
            level=logging.INFO,
            stream=sys.stdout,  # for redirecting the output
            force=True
        )
    else:
        logging.basicConfig(
            format="SmartCompiler %(levelname)s: %(message)s",
            level=logging.WARNING,
            stream=sys.stdout,
            force=True
        )

config_log()

import smart_emulator
from smart_compiler import compile_smart, address_for_RAM
from compiler_tool import compiler_data_run
from compiler_tool.color_tool import Colors
from compiler_tool.smart_exception import SmartError


ERASE_PROGRESSBAR = "\033[2K\033[1G"

SYMBOL_OK = False

TEST_OK = "✔️   " if SYMBOL_OK else f"{Colors.GREEN}OK{Colors.RESET}  "
TEST_ERROR = "❌   " if SYMBOL_OK else f"{Colors.RED}ERR{Colors.RESET}  "

exit_error = lambda: sys.exit(1)

class TestError(Exception):
    """Main Exception for test."""
    pass

class StopTest(TestError):
    """This exception is for stop the test."""
    pass

class OutputError(TestError):
    """If the output of programme are not good."""
    pass

def address_for_var(var_address_offset:int) -> str:
    """return the address on litel byte format for the address of a variable using the start adresse of START_ADRESS_VAR"""
    return address_for_RAM(START_ADRESS_VAR + var_address_offset)

class Test:
    """This class is for testing all functionalities of smart."""
    def __init__(
            self,
            name:str,
            code:str,
            output:str | None="",
            compile_output:str="",
            compile_only:bool=False,
            sucess:bool=True,
            stdin_test:str="",
            max_op:int=10000,
            no_log:bool=False,
            auto_confirm:bool=False,
            optimize_mode:bool=False,
            advanced_value_len:int | None = None
        ):
        """
        Set information about test.
        """
        self.name = name
        self.code = code
        self.compile_only = compile_only
        self.output = output + "\n\nEnd of run" if output is not None else output
        self.compile_output = compile_output
        self.sucess = sucess
        self.stdin_test = stdin_test
        self.max_op = max_op
        self.no_log = no_log
        self.auto_confirm = auto_confirm
        self.optimize_mode = optimize_mode
        self.advanced_value_len = advanced_value_len

    def show_test(self, start_compilation:bool=True) -> None:
        """Print the detail of test"""
        print(
            f"{Colors.BG_BLUE}\t\tTest: {self.name}{Colors.RESET}",
            f"{Colors.GREEN}INFO:{Colors.RESET}",
            f"Compile only: {self.compile_only}",
            f"Normal sucess: {self.sucess}",
            f"{Colors.YELLOW}Starting compilation...{Colors.RESET}" if start_compilation else "",

            sep="\n"
        )

    def switch_stdin(self) -> None:
        """If the auto confrim is True, set the classique stdin."""
        if self.auto_confirm:
            print(f"{Colors.YELLOW}Switch stdin file... Can cause errors...{Colors.RESET}")
            sys.stdin.close()
            sys.stdin = self.sauv_stdin
            os.remove("auto_confirm.txt")


    def run(self) -> None:
        """This function is for running the test."""
        global all_ok, error_counter

        compiler_data_run.reset_data()

        if self.optimize_mode:
            compiler_data_run.optimize_mode = True

        if self.advanced_value_len is not None:
            compiler_data_run.set_advanced_value_len(self.advanced_value_len)

        with open("test/test.sma", "w", encoding="utf-8") as f:
            f.write(self.code)

        self.show_test()

        error = False
        error_output = ""
        compilation_error = False

        if self.no_log:
            logging.basicConfig(
                format="SmartCompiler %(levelname)s: %(message)s",
                level=logging.CRITICAL,
                stream=sys.stdout,
                force=True
            )

        try:
            if self.auto_confirm:
                print(f"{Colors.YELLOW}Switch stdin file... Can cause errors...{Colors.RESET}")

                with open("auto_confirm.txt", "w", encoding="utf-8") as f:
                    f.write("n\n" * 100)

                self.sauv_stdin = sys.stdin
                sys.stdin = open("auto_confirm.txt", "r", encoding="utf-8")

            self.code_compile = compile_smart("test/test.sma", make_file=False, thread_mode = [False, "", False, False], first_call=True, call_test_mode=True)

            self.switch_stdin()


            if "  " in self.code_compile:
                raise OutputError(f"{Colors.RED}Double space on output. Risk of error with address counting...{Colors.RESET}")

            # control invalid characters on output:
            if any(c not in "0123456789ABCDEF " for c in self.code_compile[len("0400: "):]):  # control if a character is not a hex or space
                invalid_char = ""

                for char in self.code_compile[len("0400: "):]:
                    if char not in "0123456789ABCDEF ":
                        invalid_char = char
                        break

                print("Bad compile output:", self.code_compile.replace(invalid_char, f"{Colors.RED}{Colors.BOLD}{invalid_char}{Colors.RESET}"), sep="\n")
                raise OutputError(f"{Colors.RED}Invalid characters on output. The caracter on the hex program are not 0 to F or space. First bad character find: {invalid_char}{Colors.RESET}")

            if self.code_compile != self.compile_output:
                if self.compile_only:
                    raise OutputError(f"The output of compilation is not good:\n{self.code_compile}")

        except SmartError as se:
            self.switch_stdin()
            error = True
            compilation_error = True
            error_output = str(se)

        except Exception as e:
            self.switch_stdin()
            error = True
            error_output = "Smart Emulator error: " + str(e)

        else:

            if not self.compile_only:
                try:
                    output = smart_emulator.start_test(self.code_compile, self.max_op, stdin=self.stdin_test)

                    if "[emulator error: " in output:
                        raise OutputError(f"The emulator have an error (given on the output):\n{output}")

                    if self.output is not None and output != self.output:
                        raise OutputError(f"The output of programme is not good:\n{output}")

                except smart_emulator.EmulatorStdinError as e:
                    print(f"{Colors.RED}The programm try to read on entry but the entry is end.{Colors.RESET}\n{Colors.MAGENTA}It caused by too call to input function...{Colors.RESET}")

                    error = True
                    error_output = str(e)

                except smart_emulator.EmulatorMaxOPError as e:
                    print(f"{Colors.RED}The programm exeded the max operation limit ({self.max_op}).{Colors.RESET}\n{Colors.MAGENTA}It can be caused by an infinite loop...{Colors.RESET}")

                    error = True
                    error_output = str(e)

                except TimeoutError as e:
                    print(str(e))

                except OutputError as oe:
                    error = True
                    error_output = str(oe)

                except Exception as e:
                    error = True
                    error_output = str(e)

        if (error and self.sucess) or (not(error) and not(self.sucess)):
            all_ok = False
            error_counter += 1

            print(
                f"{ERASE_PROGRESSBAR}{TEST_ERROR}{Colors.BG_RED}ERROR: Test failed{Colors.RESET}",
                f"{Colors.RED}{'Compilation error' if compilation_error else 'Runtime error'}",
                f"Error output: {error_output}{Colors.RESET}",

                sep="\n"
            )

            reply = input("Continue test ? (y/n): ")

            if reply.lower() == "n":
                raise StopTest("Test stopped by user")

            print(end="\n"*10)

        else:

            print(f"{ERASE_PROGRESSBAR}{TEST_OK}{Colors.BG_GREEN}Test OK{Colors.RESET}", end="\n"*10)

        if self.no_log:   # set the original log
            config_log()

class ModuleTest(Test):
    """This class is for testing a Smart code with some modules (in different files)."""
    def __init__(self, name:str, code_modules:list[tuple[str, str]], output:str="", compile_output:str="", compile_only:bool=False, sucess:bool=True, stdin_test:int=10000, no_log:bool=False):
        super().__init__(name, code_modules[0][1], output, compile_output, compile_only, sucess, stdin_test, no_log)

        self.code_modules = code_modules[1:]    # get all modules except main module

    '''def show_module_test(self) -> None:
        """Print the detail of module test"""
        print(f"{Colors.BG_BLUE}Test with some modules:{Colors.RESET}")
        self.show_test()'''

    def run_modules(self) -> None:
        """This function make all module and run test.
        Next delete the modules."""

        for module in self.code_modules:
            with open(f"test/{module[0]}", "w", encoding="utf-8") as f:
                f.write(module[1])

        self.run()

        for module in self.code_modules:
            os.remove(f"test/{module[0]}")

LIB_PATH = {
    "screen_tool": ("smart_lib/screen_tool/screen_tool.sma",),
    "string": ("smart_lib/string/convert.sma", "smart_lib/string/string.sma"),
    "input": ("smart_lib/input/readkeys.sma",)
}

def control_lib() -> bool:
    """Return True if all library are good."""
    if not Path(PATH_LIB["global"]).is_dir():
        print(f"{Colors.YELLOW}Warning: missing global lib directory ({PATH_LIB['global']}). The library test will be skip.{Colors.RESET}.")
        return False
    elif not Path(PATH_LIB["smart"]).is_dir():
        print(f"{Colors.YELLOW}Warning: missing Smart lib directory ({PATH_LIB['smart']}). The library test will be skip.{Colors.RESET}.")
        return False

    for lib, path in LIB_PATH.items():
        for p in path:
            lib_path = os.path.join(PATH_LIB["base"], p)

            if sys.platform == "win32":
                lib_path = lib_path.replace("/", "\\")

            if not Path(lib_path).is_file():
                print(f"{Colors.YELLOW}Warning: missing library file ({lib_path}), of {lib} library. The library test will be skip.{Colors.RESET}.")
                return False

    return True


try:

    smart_emulator.GUI_MODE = False
    smart_emulator.on_test = True

    os.makedirs("test", exist_ok=True)

    all_ok = True
    error_counter = 0

    if control_lib():

        TEST_LIB = (
            Test(
                "Test library import",  # test for import all library. When a new library is added, add a test for it.
                code="""
                    // --- screen tool ---
                    import "screen_tool/screen_tool.sma";

                    // --- string library ---
                    import "string/convert.sma";
                    import "string/string.sma";

                    // --- input library ---
                    import "input/readkeys.sma";

                    // --- random library ---
                    import "random/random.sma";

                    print: "OK";
                """,
                output="OK"
            ),
            # --- screen tool ---
            Test(
                "Test screen tool",
                code="""
                    import "screen_tool/screen_tool.sma";
                    screen_clean:;
                    print: "OK";
                """,
                output='\n' * 24 + "OK"
            ),
            # --- string library ---
            Test(
                "Test convert",
                code="""
                    import "string/convert.sma";
                    .a = int_to_char: 1;
                    print: .a;

                    .b = char_to_int: '1';
                    if .b == 1{;
                        print: "OK";
                    }
                """,
                output="1OK"
            ),
            Test(
                "count test - string lib",
                code="""
                    import "string/string.sma";

                    ~my_string = "AAABBBB";

                    // ---
                    .count_a = count: ~my_string, 'A';
                    .count_b = count: ~my_string, 'B';

                    print: .count_a + '0';
                    print: .count_b + '0';

                    // ---

                    .count_null = count: ~my_string, 0;
                    print: .count_null + '0';

                    // ---

                    .imediate_count = count: "AABBCC", 'C';
                    print: .imediate_count + '0';

                    // ---

                    .count_0 = count: "AAA", 'B';
                    print: .count_0 + '0';

                    print: "OK";
                """,
                output="34>20OK"
            ),
            Test(
                "in test - string lib",
                code="""
                    import "string/string.sma";

                    .result = in: "ABCD", 'A';
                    print: .result + '0';

                    .result = in: "ABCD", '1';
                    print: .result + '0';

                    ~my_string = "1234";
                    .result = in: ~my_string, '1';
                    print: .result + '0';

                    .result = in: ~my_string, 0;    // the null byte after "1234"
                    print: .result + '0';
                """,
                output="1011"
            ),
            Test(
                "str_len test - string lib",
                code="""
                    import "string/string.sma";

                    .result = str_len: "AAA";
                    print: .result + '0';

                    ~my_list = ['A', 'B', 0, 1, 2, 3];
                    .result = str_len: ~my_list;
                    print: .result + '0';

                    ~my_string = "A";
                    ~my_string[-1] = 'A';
                    .result = str_len: ~my_string; // it return 21
                    print: .result + '0';
                """,
                output=f"36{chr(ord('0')+21)}"
            ),
            # --- input library ---
            Test(
                "Test readkeys",
                code=r"""
                    import "input/readkeys.sma";

                    ~my_string = "";

                    // read 21 character (len of string):
                    readkeys: ~my_string, False;  // on ~my_string will be the input from keyword.

                    print: ~my_string;

                    ~my_string = ""; // reset the string

                    // read while the caracter is not '\r' or 21 was read:
                    readkeys: ~my_string, '\r';
                    print: ~my_string;
                """,
                stdin_test="FIRST LINE INPUT     LINE2\r",
                output="FIRST LINE INPUT     LINE2\n" # the \r on emulator is replace by \n
            ),
            # --- random library ---
            Test(
                "random - random_sum",
                code="""
                    import "random/random.sma";
                    .random_value = random_sum:;
                    print: .random_value;
                """,
                output=None # impossible to know the output.
            ),
            Test(
                "random - random_sub",
                code="""
                    import "random/random.sma";
                    .random_value = random_sub:;
                    print: .random_value;
                """,
                output=None # impossible to know the output.
            ),
            Test(
                "random - random_press",
                code="""
                    import "random/random.sma";
                    .random_value = random_press:;
                    print: .random_value;
                """,
                compile_only=True,
                compile_output=f"0400: A9 00 8D {address_for_var(0x00)} A9 00 8D {address_for_var(0x01)} 20 {'51 04'} 8D {address_for_var(0x03)} AD {address_for_var(0x03)} 8D {address_for_var(0x02)} AD {address_for_var(0x02)} 20 {'EF FF'} 00 8E {address_for_var(0x00)} 6D {address_for_var(0x00)} 8C {address_for_var(0x00)} 6D {address_for_var(0x00)} BA 8E {address_for_var(0x00)} 6D {address_for_var(0x00)} 8D {address_for_var(0x01)} AD {address_for_var(0x01)} 60 8E {address_for_var(0x00)} ED {address_for_var(0x00)} 8C {address_for_var(0x00)} ED {address_for_var(0x00)} BA 8E {address_for_var(0x00)} ED {address_for_var(0x00)} 8D {address_for_var(0x01)} AD {address_for_var(0x01)} 60 E8 AD {'11 D0'} 10 FA 8E {address_for_var(0x00)} AD {address_for_var(0x00)} 60 "
            ),
            # --- advanced number lib ---
            Test(
                "Test long int library",
                """
                    import "advanced_number/long_int.sma";

                    ~advanced_int_1 = l200100;
                    ~advanced_int_2 = l300004;

                    ~result_long_int = [];

                    add_long_int: ~advanced_int_1, ~advanced_int_2, ~result_long_int;

                    if ~result_long_int == l500104 {;
                        print: "OK";
                    }
                """,
                output="OK"
            ),
            Test(
                "Test long int library with negative",
                code="""
                    import "advanced_number/long_int.sma";

                    ~advanced_int_1 = l-200100;
                    ~advanced_int_2 = l300004;
                    ~result_long_int = [];
                    add_long_int: ~advanced_int_1, ~advanced_int_2, ~result_long_int;
                    if ~result_long_int == l99904 {;
                        print: "OK";
                    }
                """,
                output="OK"
            ),
            Test(
                "Test special case with long int",
                code="""
                    import "advanced_number/long_int.sma";
                    ~long_int_1 = l65535;
                    ~long_int_2 = l65281;
                    ~result = [];

                    add_long_int: ~long_int_1, ~long_int_2, ~result;

                    if ~result == l130816 {;
                        print: "OK";
                    }
                """,
                output="OK"
            ),
            Test(
                "Operator l+",
                code="""
                    import "advanced_number/long_int.sma";

                    ~long_int_1 = l2000;
                    ~long_int_2 = l1000;

                    ~result_long_int = ~long_int_1 l+ ~long_int_2;

                    if ~result_long_int == l3000 {;
                        print: "OK";
                    }
                    if ~result_long_int == l6546546 {;
                        print: "ERROR";
                    }
                """,
                output="OK"
            ),
            Test(
                "operator l+ without lib",
                code="""
                    ~long_int_1 = l2000;
                    ~long_int_2 = l1000;
                    ~result_long_int = ~long_int_1 l+ ~long_int_2;
                    if ~result_long_int == l3000 {;
                        print: "OK";
                    }
                """,
                output="OK",
                sucess=False
            ),
            Test(
                "Overflow long int",
                code=f"""
                    import "advanced_number/long_int.sma";
                    ~long_int_1 = l{2**(21*8-1) - 1};
                    ~long_int_2 = l1;
                    ~result_long_int = ~long_int_1 l+ ~long_int_2;

                    ~comparator = l-{2**(21*8-1)};

                    if ~result_long_int == ~comparator {{;
                        print: "OK";
                    }}
                """,
                output="OK"
            ),
            Test(
                "Overflow long int with comparator",
                code=f"""
                    import "advanced_number/long_int.sma";
                    ~long_int_1 = l{2**(21*8-1) - 1};
                    ~long_int_2 = l1;
                    ~result_long_int = ~long_int_1 l+ ~long_int_2;

                    if ~result_long_int == l-{2**(21*8-1)} {{;
                        print: "OK";
                    }}
                """,
                output="OK"
            ),
            Test(
                "Direct value for long int +",
                code="""
                    import "advanced_number/long_int.sma";

                    ~result_long_int = l2000 l+ l1000;

                    if ~result_long_int == l3000 {;
                        print: "OK";
                    }
                """,
                output="OK"
            ),
            Test(
                "Tow complement of 1",
                code="""
                    import "advanced_number/long_int.sma";

                    ~source = l1;
                    ~result = [];
                    twos_complement_long_int: ~source, ~result;

                    if ~result == l-1 {;
                        print: "OK";
                    } else {;
                        print: "ERROR";
                    }
                """,
                output="OK"
            ),
            Test(
                "Tow complement of -1",
                code="""
                    import "advanced_number/long_int.sma";

                    ~source = l-1;
                    ~result = [];
                    twos_complement_long_int: ~source, ~result;

                    if ~result == l1 {;
                        print: "OK";
                    } else {;
                        print: "ERROR";
                    }
                """,
                output="OK"
            ),
            Test(
                "Tow complement of 0",
                code="""
                    import "advanced_number/long_int.sma";

                    ~source = l0;
                    ~result = [];
                    twos_complement_long_int: ~source, ~result;

                    if ~result == l0 {;
                        print: "OK";
                    } else {;
                        print: "ERROR";
                    }
                """,
                output="OK"
            ),
            Test(
                "Tow complement function test",
                code="""
                    import "advanced_number/long_int.sma";

                    ~source = l65536;
                    ~result = [];
                    twos_complement_long_int: ~source, ~result;

                    if ~result == l-65536 {;
                        print: "OK";
                    } else {;
                        print: "ERROR";
                    }
                """,
                output="OK"
            ),
            Test(
                "Tow complement of a multi-byte negative number",
                code="""
                    import "advanced_number/long_int.sma";

                    ~source = l-65536;
                    ~result = [];
                    twos_complement_long_int: ~source, ~result;

                    if ~result == l65536 {;
                        print: "OK";
                    } else {;
                        print: "ERROR";
                    }
                """,
                output="OK"
            ),
            Test(
                "Substraction of 2 long int",
                code="""
                    import "advanced_number/long_int.sma";

                    ~my_long_int_1 = l1000;
                    ~my_long_int_2 = l500;

                    ~result = l0;

                    sub_long_int: ~my_long_int_1, ~my_long_int_2, ~result;

                    if ~result == l500 {;
                        print: "OK";
                    } else {;
                        print: "KO";
                    }

                    ~my_long_int_1 = l6546846;
                    ~my_long_int_2 = l9879135468;

                    ~result = l0;

                    sub_long_int: ~my_long_int_1, ~my_long_int_2, ~result;

                    if ~result == l-9872588622 {;
                        print: "OK";
                    } else {;
                        print: "KO";
                    }
                """,
                output="OKOK"
            ),
            Test(
                "Substraction with negative numbers",
                code="""
                    import "advanced_number/long_int.sma";

                    ~result = l0;
                    sub_long_int: l-1000, l500, ~result;
                    if ~result == l-1500 {;
                        print: "OK";
                    } else {;
                        print: "KO";
                    }

                    ~result = l0;
                    sub_long_int: l-6546546, l-23168767659, ~result;
                    if ~result == l23162221113 {;
                        print: "OK";
                    } else {;
                        print: "KO";
                    }
                """,
                output="OKOK"
            ),
            Test(
                "Operator l_",
                code="""
                    import "advanced_number/long_int.sma";

                    ~long_int_1 = l2000;
                    ~long_int_2 = l1000;
                    ~result_long_int = ~long_int_1 l_ ~long_int_2;

                    if ~result_long_int == l1000 {;
                        print: "OK";
                    } else {;
                        print: "KO";
                    }
                """,
                output="OK"
            ),
            Test(
                "Direct values for long int -",
                code="""
                    import "advanced_number/long_int.sma";

                    ~result_long_int = l2000 l_ l3000;

                    if ~result_long_int == l-1000 {;
                        print: "OK";
                    } else {;
                        print: "KO";
                    }
                """,
                output="OK"
            ),
            Test(
                "Operator l_ with negative numbers",
                code="""
                    import "advanced_number/long_int.sma";

                    ~result = l-1000 l_ l500;
                    if ~result == l-1500 {;
                        print: "OK";
                    } else {;
                        print: "KO";
                    }

                    ~result = l1000 l_ l-500;
                    if ~result == l1500 {;
                        print: "OK";
                    } else {;
                        print: "KO";
                    }

                    ~result = l-1000 l_ l-500;
                    if ~result == l-500 {;
                        print: "OK";
                    } else {;
                        print: "KO";
                    }
                """,
                output="OKOKOK"
            ),
            Test(
                "Overflow long int with l_",
                code=f"""
                    import "advanced_number/long_int.sma";

                    ~max_value = l{2**(21*8-1) - 1};
                    ~min_value = l-{2**(21*8-1)};

                    ~result = ~max_value l_ l-1;
                    if ~result == ~min_value {{;
                        print: "OK";
                    }} else {{;
                        print: "KO";
                    }}

                    ~result = ~min_value l_ l1;
                    if ~result == ~max_value {{;
                        print: "OK";
                    }} else {{;
                        print: "KO";
                    }}
                """,
                output="OKOK"
            ),
            Test(
                "operator l_ without lib",
                code="""
                    ~long_int_1 = l2000;
                    ~long_int_2 = l1000;
                    ~result_long_int = ~long_int_1 l_ ~long_int_2;
                """,
                sucess=False
            ),
            # --- advanced 2d lib ---
            Test(
                "Advanced 2D",
                code="""
                    import "advanced_2D/advanced_2D.sma";

                    ~_2d_list = [];

                    set_advanced_2d_base: ~_2d_list, 0, ['0', '1'];
                    set_advanced_2d_base: ~_2d_list, 1, ['2', '3'];
                    set_advanced_2d_base: ~_2d_list, 2, ['4', '5'];
                    set_advanced_2d_base: ~_2d_list, 3, ['6', '7'];

                    .my_value = get_advanced_2d: ~_2d_list, 2, 0;
                    print: .my_value;

                    .my_value = get_advanced_2d: ~_2d_list, 3, 1;
                    print: .my_value;
                """,
                advanced_value_len=22,
                output="47"
            ),
            Test(
                "List of string with advanced 2D",
                code="""
                    import "advanced_2D/advanced_2D.sma";

                    ~list_of_str = [];

                    set_advanced_2d_base: ~list_of_str, 0, "AB";
                    set_advanced_2d_base: ~list_of_str, 1, "CD";
                    set_advanced_2d_base: ~list_of_str, 2, "EF";

                    .my_value = get_advanced_2d: ~list_of_str, 0, 1;
                    print: .my_value;

                    .my_value = get_advanced_2d: ~list_of_str, 2, 0;
                    print: .my_value;

                    // get the string:
                    ~my_string = "";
                    get_advanced_2d_base: ~list_of_str, 0, ~my_string;
                    print: ~my_string;

                    get_advanced_2d_base: ~list_of_str, 1, ~my_string;
                    print: ~my_string;

                    set_advanced_2d: ~list_of_str, 1, 0, '1';
                    .my_value = get_advanced_2d: ~list_of_str, 1, 0;
                    print: .my_value;
                """,
                output="BCABCD1",
                advanced_value_len=22
            ),
            Test(
                "set_advanced_2d function test",
                code="""
                    import "advanced_2D/advanced_2D.sma";

                    ~list_2d = [];
                    set_advanced_2d: ~list_2d, 0, 0, 'A';
                    set_advanced_2d: ~list_2d, 0, 1, 'B';

                    .my_value = get_advanced_2d: ~list_2d, 0, 0;
                    print: .my_value;
                    .my_value = get_advanced_2d: ~list_2d, 0, 1;
                    print: .my_value;
                """,
                output="AB",
                advanced_value_len=22
            ),
            Test(
                "Long int on advanced 2D",
                code="""
                    import "advanced_2D/advanced_2D.sma";
                    ~list_2d = [];
                    set_advanced_2d_base: ~list_2d, 0, l1000;

                    ~long_int = l0;
                    get_advanced_2d_base: ~list_2d, 0, ~long_int;
                    if ~long_int == l1000 {;
                        print: "OK";
                    }

                    set_advanced_2d_base: ~list_2d, 1, ~long_int;
                    ~long_int_2 = l0;
                    get_advanced_2d_base: ~list_2d, 1, ~long_int_2;
                    if ~long_int_2 == l1000 {;
                        print: "OK";
                    }
                """,
                output="OKOK",
                advanced_value_len=22
            ),
            Test(
                "Some usage of advanced 2D lib",
                code="""
                    import "advanced_2D/advanced_2D.sma";

                    ~my_advanced_2d = []; // empty advanced value

                    // ~~~~~~ Set advanced value at index ~~~~~~

                    set_advanced_2d_base: ~my_advanced_2d, 0, "AB"; // set the advanced value (str) at index 0
                    set_advanced_2d_base: ~my_advanced_2d, 1, l31065; // set the advanced value (long int) at index 1
                    set_advanced_2d_base: ~my_advanced_2d, 2, [1,2]; // set the advanced value (list) at index 2
                    set_advanced_2d_base: ~my_advanced_2d, 3, []; // set and empty advanced value at index 3

                    // ~~~~~~ Get the advanced value from index ~~~~~~

                    ~result = []; // variable for get the advanced value

                    get_advanced_2d_base: ~my_advanced_2d, 0, ~result; // get the advanced value at index 0
                    print: ~result; // AB

                    get_advanced_2d_base: ~my_advanced_2d, 1, ~result;
                    if ~result == l31065 {;
                        print: "LONG INT OK";
                    }

                    get_advanced_2d_base: ~my_advanced_2d, 2, ~result;
                    print: ~result[0] + '0'; // 1
                    print: ~result[1] + '0'; // 2

                    get_advanced_2d_base: ~my_advanced_2d, 3, ~result;
                    print: ~result; // Nothing will be printed (empty advanced value)

                    // ~~~~~~ Change simple value ~~~~~~

                    set_advanced_2d: ~my_advanced_2d, 0, 0, '1'; // change the first character of the string at index 0
                    set_advanced_2d: ~my_advanced_2d, 3, 0, 'A'; // This advanced value is now not empty

                    // ~~~~~~ Get simple value from advanced 2D ~~~~~~

                    .result_simple = 0; // variable for get the simple value

                    .result_simple = get_advanced_2d: ~my_advanced_2d, 0, 0; // get the first character of the string at index 0
                    print: .result_simple; // 1

                    .result_simple = get_advanced_2d: ~my_advanced_2d, 2, 0;
                    print: .result_simple + '0'; // 1

                    .result_simple = get_advanced_2d: ~my_advanced_2d, 3, 0;
                    print: .result_simple; // A
                """,
                output="ABLONG INT OK1211A",
                advanced_value_len=22
            ),
            Test(
                "Test list of list",
                code="""
                    import "advanced_2D/advanced_2D.sma";

                    ~my_advanced_2d = [];

                    // ~~~~~~ Set advanced value at index ~~~~~~

                    set_advanced_2d_base: ~my_advanced_2d, 1, [0x03, 0xE8];

                    // ~~~~~~ Get the advanced value from index ~~~~~~

                    ~result = []; // variable for get the advanced value

                    get_advanced_2d_base: ~my_advanced_2d, 1, ~result;
                    if ~result == [0x03, 0xE8] {;
                        print: "LIST OK";
                    }
                    print: "OK";
                """,
                output="LIST OKOK",
                advanced_value_len=22
            )
        )
    else:
        input("Press enter to continue...")
        TEST_LIB = ()

    ERROR_VARIABLE_KEYWORD = tuple(  # the test for a variable with a reserved name
        Test(
            f"Error set variable named {keyword}",
            code=f".{keyword} = 1;",
            sucess=False
        ) for keyword in SMART_KEYWORD
    )

    TEST_DOCS = (  # This test check the exemple of code on the documentation (readme)
        Test(
            "Advanced number lib - add and sub",
            code="""
                import "advanced_number/long_int.sma";

                ~a = l2000;
                ~b = l1000;
                ~result = l0;

                add_long_int: ~a, ~b, ~result;
                if ~result == l3000 {;
                    print: "ADD OK";
                }

                sub_long_int: ~a, ~b, ~result;
                if ~result == l1000 {;
                    print: "SUB OK";
                }

                twos_complement_long_int: ~a, ~result;
                if ~result == l-2000 {;
                    print: "NEG OK";
                }
            """,
            output="ADD OKSUB OKNEG OK"
        ),
        Test(
            "Advanced number lib - operator l+ and l_",
            code="""
                import "advanced_number/long_int.sma";

                ~sum = l2000 l+ l1000;
                if ~sum == l3000 {;
                    print: "2000 + 1000 = 3000";
                }

                ~difference = l2000 l_ l3000;
                if ~difference == l-1000 {;
                    print: "2000 - 3000 = -1000";
                }
            """,
            output="2000 + 1000 = 30002000 - 3000 = -1000"
        ),
        Test(
            "Advanced number lib - operator with variable",
            code="""
                import "advanced_number/long_int.sma";

                ~a = l2000;
                ~b = l1000;
                ~sum = ~a l+ ~b;
                ~difference = ~a l_ ~b;

                if ~sum == l3000 {;
                    print: "2000 + 1000 = 3000";
                }
                if ~difference == l1000 {;
                    print: "2000 - 1000 = 1000";
                }
            """,
            output="2000 + 1000 = 30002000 - 1000 = 1000"
        ),
        # --- README.md ---
        Test(
            'README.md:152 - long int value',
            code=r"""
                ~my_long_int = l98794612316549;
                if ~my_long_int == l98794612316549 {;
                    print: "THE LONG INT IS GOOD!";
                }
            """,
            output='THE LONG INT IS GOOD!',
        ),
        Test(
            'README.md:190 - Using registers',
            code=r"""
                A = 0x00;  // put the hex value into A
                A = 'B'; // put the character B into A
                print: A;
            """,
            output='B',
        ),
        Test(
            'README.md:205 - compiletime define',
            code=r"""
                compiletime define MY_CONSTANT to 'A';

                print: MY_CONSTANT;

                compiletime define MY_CODE to print: "HELLO";

                MY_CODE;
            """,
            output='AHELLO',
        ),
        Test(
            'README.md:221 - Redefine',
            code=r"""
                compiletime define MY_CONSTANT to 'A';
                print: MY_CONSTANT; // A
                compiletime define MY_CONSTANT to 'B'; // Warning: redefine MY_CONSTANT
                print: MY_CONSTANT; // B
            """,
            output='AB',
        ),
        Test(
            'README.md:236 - compiletime debug',
            code=r"""
                compiletime debug True;
                // or
                compiletime debug 1;
            """,
            output='COMPILETIME DEBUG 1\n',
        ),
        Test(
            'README.md:244 - compiletime debug',
            code=r"""
                compiletime debug False;
                // or
                compiletime debug 0;
            """,
            output='',
        ),
        Test(
            'README.md:257 - compiletime debug',
            code=r"""
                compiletime debug True;
                .a = 1;
                .b = 2;
                .é = 3; // the character 'é' can't be print
                print: 'A';
            """,
            output=".A = 1\n.B = 2\n.? = 3\nPRINT: 'A'\nA",
        ),
        Test(
            'README.md:296 - compiletime realloc',
            code=r"""
                .a = 1;
                compiletime realloc .a to .b;
                .b = 'A';
                print: .b;
            """,
            output='A',
        ),
        Test(
            'README.md:306 - compiletime realloc',
            code=r"""
                .a = 'A';
                compiletime realloc .a to .b;
                print: .b; // A
            """,
            output='A',
        ),
        Test(
            'README.md:329 - compiletime log',
            code=r"""
                // your library
                def function{;
                    // code of function
                }

                .constent = 1;

                compiletime log "Library was successfully compiled!";
                print: .constent + '0';
            """,
            output='1',
        ),
        Test(
            'README.md:349 - compiletime checkversion',
            code=r"""
                compiletime checkversion 0.0.0;
            """,
            output='',
        ),
        Test(
            'README.md:430 - Increment and decrement variable',
            code=r"""
                .my_variable = 1;
                .my_variable++; // increment .my_variable to 2
                .my_variable--; // decrement .my_variable to 1
                print: .my_variable + '0';
            """,
            output='1',
        ),
        Test(
            'README.md:440 - Increment and decrement variable',
            code=r"""
                ~str = "AAA";
                ~str[0]++; // increment the first char of ~str to 'B'
                print: ~str; // print "BAA"
            """,
            output='BAA',
        ),
        Test(
            'README.md:500 - Operator for advanced value',
            code=r"""
                import "advanced_number/long_int.sma";
            """,
            output='',
        ),
        Test(
            'README.md:510 - Long int addition l+',
            code=r"""
                import "advanced_number/long_int.sma";
                ~result = l20000 l+ l1000;
                if ~result == l21000{;
                    print: "THE RESULT IS GOOD!";
                }
            """,
            output='THE RESULT IS GOOD!',
        ),
        Test(
            'README.md:524 - Long int subtraction l_',
            code=r"""
                import "advanced_number/long_int.sma";
                ~result = l20000 l_ l1000;
                if ~result == l19000{;
                    print: "THE RESULT IS GOOD!";
                }
            """,
            output='THE RESULT IS GOOD!',
        ),
        Test(
            'README.md:544 - Example',
            code=r"""
                .a = "ABC" == "ABC";

                .b = l1649 == l1649;

                .c = 10 == 10;

                .d = 'A' == 65;
                print: .a + '0';
                print: .b + '0';
                print: .c + '0';
                print: .d + '0';
            """,
            output='1111',
        ),
        Test(
            'README.md:568 - Condition',
            code=r"""
                if False{;
                    print: "IF CODE";
                }
                elif True{;
                    print: "ELIF CODE";
                }
            """,
            output='ELIF CODE',
        ),
        Test(
            'README.md:581 - Condition',
            code=r"""
                if False{;
                    print: "IF CODE";
                }
                else{;
                    print: "ELSE CODE";
                }
            """,
            output='ELSE CODE',
        ),
        Test(
            'README.md:592 - Example',
            code=r"""
                if True == True{;
                    print: "THE CONDITION IS TRUE";
                }
            """,
            output='THE CONDITION IS TRUE',
        ),
        Test(
            'README.md:618 - Syntax',
            code=r"""
                while True{;
                    print: "INFINIT LOOP";
                }
                // you can set any condition:
                .my_variable = 1;
                while 1 == .my_variable{;
                    // ...
                }
            """,
            compile_only=True,
            compile_output='0400: A9 01 C9 00 D0 03 4C 48 04 A9 49 20 EF FF A9 4E 20 EF FF A9 46 20 EF FF A9 49 20 EF FF A9 4E 20 EF FF A9 49 20 EF FF A9 54 20 EF FF A9 20 20 EF FF A9 4C 20 EF FF A9 4F 20 EF FF A9 4F 20 EF FF A9 50 20 EF FF 4C 00 04 A9 01 8D 00 02 A9 01 CD 00 02 D0 04 A9 01 D0 02 A9 00 C9 00 D0 03 4C 64 04 4C 4D 04 00 ',
        ),
        Test(
            'README.md:653 - for loop',
            code=r"""
                .a = 0;
                .b = 10;
                .c = 1;

                for .i in |.a + 1|.b * 2|.c|{;
                    print: 'A';
                }
            """,
            output='AAAAAAAAAAAAAAAAAAA',
        ),
        Test(
            'README.md:664 - for loop',
            code=r"""
                ~string = "ABCDEFG";
                for .char in ~string {;
                    print: .char;
                }
            """,
            output='ABCDEFG',
        ),
        Test(
            'README.md:679 - If start is more than end',
            code=r"""
                for .i in |10|5|1|{;
                    print: 'A';
                }
            """,
            output='AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA',
        ),
        Test(
            'README.md:691 - If the counter is never equal to end value',
            code=r"""
                for .i in |0|5|2|{;
                    print: 'A';
                }
            """,
            compile_only=True,
            compile_output='0400: A9 02 8D 04 02 A9 00 8D 03 02 A9 05 8D 02 02 AD 03 02 8D 00 02 CD 02 02 D0 03 4C 2C 04 18 6D 04 02 8D 03 02 A9 41 20 EF FF 4C 0F 04 00 ',
        ),
        Test(
            'README.md:700 - If the counter is never equal to end value',
            code=r"""
                // for loop with current value of the loop:
                for .i in |0|10|1|{;
                    print: '0' + .i;
                }
                // for loop without current value of the loop:
                for _ in |0|10|1|{;
                    print: 'A';
                }
            """,
            output='0123456789AAAAAAAAAA',
        ),
        Test(
            'README.md:719 - Syntax',
            code=r"""
                // on while
                while True{;
                    print: 'A';
                    break;  // go out of loop.
                    print: "THIS CODE WILL NOT RUN";
                }

                // on for
                for .i in |0|10|1|{;
                    print: 'A';
                    break;  // go out of loop.
                    print: "THIS CODE WILL NOT RUN";
                }
            """,
            output='AA',
        ),
        Test(
            'README.md:741 - Syntax',
            code=r"""
                // on for:
                for .i in |0|10|1|{;
                    print: 'B';
                    continue;  // restart the loop
                    // the code after will not run
                }

                // on while:
                while True{;
                    print: 'A';
                    continue;  // restart the loop
                    // the code after will not run
                }
            """,
            compile_only=True,
            compile_output='0400: A9 01 8D 04 02 A9 00 8D 03 02 A9 0A 8D 02 02 AD 03 02 8D 00 02 CD 02 02 D0 03 4C 2F 04 18 6D 04 02 8D 03 02 A9 42 20 EF FF 4C 0F 04 4C 0F 04 A9 01 C9 00 D0 03 4C 43 04 A9 41 20 EF FF 4C 2F 04 4C 2F 04 00 ',
        ),
        Test(
            'README.md:780 - print',
            code=r"""
                print: 0x41;  // using hex, 0x41=65 (ASCII code for A)
                print: '1'; // using a char
                print: "HELLO WORLD";   // using a str

                .my_variable = 0x42;
                print: .my_variable; // B
                print: 0x42 + 1;  // C
            """,
            output='A1HELLO WORLDBC',
        ),
        Test(
            'README.md:795 - input',
            code=r"""
                .key = input:;

                print: .key
            """,
            output='A',
            stdin_test='A',
        ),
        Test(
            'README.md:813 - goto',
            code=r"""
                #loop;

                print: "INFINITE_LOOP!";

                goto: loop;
            """,
            compile_only=True,
            compile_output='0400: A9 49 20 EF FF A9 4E 20 EF FF A9 46 20 EF FF A9 49 20 EF FF A9 4E 20 EF FF A9 49 20 EF FF A9 54 20 EF FF A9 45 20 EF FF A9 5F 20 EF FF A9 4C 20 EF FF A9 4F 20 EF FF A9 4F 20 EF FF A9 50 20 EF FF A9 21 20 EF FF 4C 00 04 00 ',
        ),
        Test(
            'README.md:828 - asm_entry',
            code=r"""
                asm_entry: "A9 41 20 EF FF";    // display A on monitor
            """,
            output='A',
        ),
        Test(
            'README.md:840 - asm_entry',
            code=r"""
                print: "AAA";   // this code change the current adress

                asm_entry: "A9 41 20 EF FF 4C @adress"; // make a infinite loop with print 'A'
            """,
            compile_only=True,
            compile_output='0400: A9 41 20 EF FF A9 41 20 EF FF A9 41 20 EF FF A9 41 20 EF FF 4C 0F 04 00 ',
        ),
        Test(
            'README.md:848 - asm_entry',
            code=r"""
                asm_entry: "A9 41 20 EF FF 4C @adress+2|"; // make a infinite loop with print 'A' without LDA on the loop.
            """,
            compile_only=True,
            compile_output='0400: A9 41 20 EF FF 4C 02 04 00 ',
        ),
        Test(
            'README.md:859 - asm_entry',
            code=r"""
                .a = 'A';

                asm_entry: "AD @var_adress:.a| 20 EF FF ";  // print .a

                ~b = "HELLO";
                asm_entry: "AD @var_adress:~b| 20 EF FF ";  // print the first char of ~b
            """,
            output='AH',
        ),
        Test(
            'README.md:894 - Build your own function',
            code=r"""
                def name_of_function{;
                    // function code
                }
            """,
            output='',
        ),
        Test(
            'README.md:906 - Build your own function',
            code=r"""
                def f: .arg1, .arg2{;
                    // code of function
                }

                // call of function:
                f: 1, 2;
                print: .arg1 + '0';
                print: .arg2 + '0';
            """,
            output='12',
        ),
        Test(
            'README.md:917 - Build your own function',
            code=r"""
                def f: ~arg1, ~arg2{;
                    // code of function
                }
                // call of function:
                f: "STR1", "STR2";
                print: ~arg1;
                print: ~arg2;
            """,
            output='STR1STR2',
        ),
        Test(
            'README.md:929 - Build your own function',
            code=r"""
                def f: *.arg1, *.arg2{;
                    .arg1 = 'A';
                    .arg2 = 'B';
                }

                .a = 0;
                .b = 0;
                f: .a, .b;

                print: .a;
                print: .b;
            """,
            output='AB',
        ),
        Test(
            'README.md:946 - Build your own function',
            code=r"""
                def returnfonction{;
                    // code of function
                    return 1;
                }
            """,
            output='',
        ),
        Test(
            'README.md:998 - Runtime error',
            code=r"""
                error 'A'; // the error code is 'A'
            """,
            output='EA',
        ),
        Test(
            'README.md:1026 - try except block',
            code=r"""
                try{;
                    // code
                }
                except{;
                    // code
                }
            """,
            output='',
        ),
        Test(
            'README.md:1036 - try except block',
            code=r"""
                try{;
                    print: "TRY BLOCK";
                    error '1';
                    print: "THIS CODE WILL NOT RUN";
                }
                except{;
                    print: "EXCEPT BLOCK";
                }
            """,
            output='TRY BLOCKEXCEPT BLOCK',
        ),
        Test(
            'README.md:1072 - Multi-threading',
            code=r"""
                thread nostack {;
                    // code of second thread
                }

                // main thread
            """,
            output='',
        ),
        Test(
            'README.md:1084 - Multi-threading',
            code=r"""
                thread nostack {;
                    while True{;
                        print: "WAITING...\r";
                    }
                }
                for .i in |0|10|1|{;
                    print: .i + '0';
                }
            """,
            compile_only=True,
            compile_output='0400: A9 67 8D 00 00 A9 04 8D 01 00 A9 01 C9 00 D0 03 4C 5A 04 A9 57 20 EF FF A9 41 20 EF FF A9 49 20 EF FF A9 54 20 EF FF A9 49 20 EF FF A9 4E 20 EF FF A9 47 20 EF FF A9 2E 20 EF FF A9 2E 20 EF FF A9 2E 20 EF FF A9 0D 20 EF FF A9 57 8D 19 00 A9 04 8D 1A 00 6C 00 00 4C 0A 04 A9 67 8D 19 00 A9 04 8D 1A 00 6C 00 00 A9 01 8D 04 02 A9 00 8D 03 02 A9 0A 8D 02 02 AD 03 02 8D 00 02 CD 02 02 D0 03 4C A4 04 18 6D 04 02 8D 03 02 AD 00 02 18 69 30 20 EF FF A9 A1 8D 00 00 A9 04 8D 01 00 6C 19 00 4C 76 04 A9 B1 8D 00 00 A9 04 8D 01 00 6C 19 00 00 ',
        ),
        Test(
            'README.md:1096 - Multi-threading',
            code=r"""
                def f{;
                    print: "FUNCTION F\r";
                }

                def g{;
                    print: "FUNCTION G\r";
                }

                thread stack{;
                    while True{;
                        f:;
                    }
                }

                while True{;
                    g:;
                }
            """,
            compile_only=True,
            compile_output='0400: A9 33 8D 00 00 A9 04 8D 01 00 A9 01 C9 00 D0 03 4C 26 04 20 5D 04 A9 23 8D 19 00 A9 04 8D 1A 00 6C 00 00 4C 0A 04 A9 33 8D 19 00 A9 04 8D 1A 00 6C 00 00 A9 01 C9 00 D0 03 4C 4F 04 20 95 04 A9 4C 8D 00 00 A9 04 8D 01 00 6C 19 00 4C 33 04 A9 5C 8D 00 00 A9 04 8D 01 00 6C 19 00 00 A9 46 20 EF FF A9 55 20 EF FF A9 4E 20 EF FF A9 43 20 EF FF A9 54 20 EF FF A9 49 20 EF FF A9 4F 20 EF FF A9 4E 20 EF FF A9 20 20 EF FF A9 46 20 EF FF A9 0D 20 EF FF 60 A9 46 20 EF FF A9 55 20 EF FF A9 4E 20 EF FF A9 43 20 EF FF A9 54 20 EF FF A9 49 20 EF FF A9 4F 20 EF FF A9 4E 20 EF FF A9 20 20 EF FF A9 47 20 EF FF A9 0D 20 EF FF 60 ',
        ),
        Test(
            'README.md:1161 - If you use the source code:',
            code=r"""
                .x = 1 + 1; // on optimize mode, the binary will have 2 instead of 1 + 1.
                .y = 1 + .x; // this expression will be not optimized by the optimize mode.
                print: .x + '0';
                print: .y + '0';
            """,
            output='23',
            optimize_mode=True,
        ),
        # --- smart_lib/global_lib/assembly/readme.md ---
        Test(
            'smart_lib/global_lib/assembly/readme.md:9 - Features',
            code=r"""
                import "assembly/simple_operation.sma";
            """,
            output='',
        ),
        Test(
            'smart_lib/global_lib/assembly/readme.md:21 - 1 byte operation',
            code=r"""
                import "assembly/simple_operation.sma";
                NOP;
                INX;
                ROR;
            """,
            compile_only=True,
            compile_output='0400: EA E8 6A 00 ',
        ),
        # --- smart_lib/global_lib/dynamic_run/readme.md ---
        Test(
            'smart_lib/global_lib/dynamic_run/readme.md:11 - Features',
            code=r"""
                import "dynamic_run/dynamic_run.sma";
            """,
            output='',
        ),
        Test(
            'smart_lib/global_lib/dynamic_run/readme.md:17 - Features',
            code=r"""
                import "dynamic_run/dynamic_run.sma";

                // the programme:
                ~code = [0xA9, 0x41, 0x20, 0xEF, 0xFF, 0x60];
                dynamic_run: ~code;
            """,
            compile_only=True,
            compile_output='0400: A9 00 8D 00 02 A9 00 8D 01 02 A9 00 8D 02 02 A9 00 8D 03 02 A9 00 8D 04 02 A9 00 8D 05 02 A9 00 8D 06 02 A9 00 8D 07 02 A9 00 8D 08 02 A9 00 8D 09 02 A9 00 8D 0A 02 A9 00 8D 0B 02 A9 00 8D 0C 02 A9 00 8D 0D 02 A9 00 8D 0E 02 A9 00 8D 0F 02 A9 00 8D 10 02 A9 00 8D 11 02 A9 00 8D 12 02 A9 00 8D 13 02 A9 00 8D 14 02 A9 60 8D 15 02 A9 A9 8D 2B 02 A9 41 8D 2C 02 A9 20 8D 2D 02 A9 EF 8D 2E 02 A9 FF 8D 2F 02 A9 60 8D 30 02 A9 00 8D 31 02 A9 00 8D 32 02 A9 00 8D 33 02 A9 00 8D 34 02 A9 00 8D 35 02 A9 00 8D 36 02 A9 00 8D 37 02 A9 00 8D 38 02 A9 00 8D 39 02 A9 00 8D 3A 02 A9 00 8D 3B 02 A9 00 8D 3C 02 A9 00 8D 3D 02 A9 00 8D 3E 02 A9 00 8D 3F 02 AD 2B 02 8D 16 02 AD 2C 02 8D 17 02 AD 2D 02 8D 18 02 AD 2E 02 8D 19 02 AD 2F 02 8D 1A 02 AD 30 02 8D 1B 02 AD 31 02 8D 1C 02 AD 32 02 8D 1D 02 AD 33 02 8D 1E 02 AD 34 02 8D 1F 02 AD 35 02 8D 20 02 AD 36 02 8D 21 02 AD 37 02 8D 22 02 AD 38 02 8D 23 02 AD 39 02 8D 24 02 AD 3A 02 8D 25 02 AD 3B 02 8D 26 02 AD 3C 02 8D 27 02 AD 3D 02 8D 28 02 AD 3E 02 8D 29 02 AD 3F 02 8D 2A 02 20 59 05 00 AD 16 02 8D 00 02 AD 17 02 8D 01 02 AD 18 02 8D 02 02 AD 19 02 8D 03 02 AD 1A 02 8D 04 02 AD 1B 02 8D 05 02 AD 1C 02 8D 06 02 AD 1D 02 8D 07 02 AD 1E 02 8D 08 02 AD 1F 02 8D 09 02 AD 20 02 8D 0A 02 AD 21 02 8D 0B 02 AD 22 02 8D 0C 02 AD 23 02 8D 0D 02 AD 24 02 8D 0E 02 AD 25 02 8D 0F 02 AD 26 02 8D 10 02 AD 27 02 8D 11 02 AD 28 02 8D 12 02 AD 29 02 8D 13 02 AD 2A 02 8D 14 02 4C 00 02 60 ',
        ),
        # --- smart_lib/global_lib/random/readme.md ---
        Test(
            'smart_lib/global_lib/random/readme.md:11 - Module random.sma',
            code=r"""
                import "random/random.sma";
            """,
            output='',
        ),
        Test(
            'smart_lib/global_lib/random/readme.md:23 - Function random_sum',
            code=r"""
                import "random/random.sma";

                .random_value = random_sum:;

                print: .random_value;
            """,
            output=None,
        ),
        Test(
            'smart_lib/global_lib/random/readme.md:35 - Function random_sub',
            code=r"""
                import "random/random.sma";

                .random_value = random_sub:;
                print: .random_value;
            """,
            output=None,
        ),
        Test(
            'smart_lib/global_lib/random/readme.md:48 - Function random_press',
            code=r"""
                import "random/random.sma";

                print: "PRESS A KEY";
                .random_value = random_press:;
                print: .random_value;
            """,
            compile_only=True,
            compile_output='0400: A9 00 8D 00 02 A9 00 8D 01 02 A9 50 20 EF FF A9 52 20 EF FF A9 45 20 EF FF A9 53 20 EF FF A9 53 20 EF FF A9 20 20 EF FF A9 41 20 EF FF A9 20 20 EF FF A9 4B 20 EF FF A9 45 20 EF FF A9 59 20 EF FF 20 88 04 8D 03 02 AD 03 02 8D 02 02 AD 02 02 20 EF FF 00 8E 00 02 6D 00 02 8C 00 02 6D 00 02 BA 8E 00 02 6D 00 02 8D 01 02 AD 01 02 60 8E 00 02 ED 00 02 8C 00 02 ED 00 02 BA 8E 00 02 ED 00 02 8D 01 02 AD 01 02 60 E8 AD 11 D0 10 FA 8E 00 02 AD 00 02 60 ',
        ),
        # --- smart_lib/smart_lib/advanced_2D/readme.md ---
        Test(
            'smart_lib/smart_lib/advanced_2D/readme.md:23 - Import the module',
            code=r"""
                import "advanced_2D/advanced_2D.sma";
            """,
            output='',
            advanced_value_len=22,
        ),
        Test(
            'smart_lib/smart_lib/advanced_2D/readme.md:50 - Use advanced 2D',
            code=r"""
                import "advanced_2D/advanced_2D.sma";

                ~my_advanced_2d = []; // empty advanced value

                // ~~~~~~ Set advanced value at index ~~~~~~

                set_advanced_2d_base: ~my_advanced_2d, 0, "AB"; // set the advanced value (str) at index 0
                set_advanced_2d_base: ~my_advanced_2d, 1, l1000; // set the advanced value (long int) at index 1
                set_advanced_2d_base: ~my_advanced_2d, 2, [1,2]; // set the advanced value (list) at index 2
                set_advanced_2d_base: ~my_advanced_2d, 3, []; // set and empty advanced value at index 3

                // ~~~~~~ Get the advanced value from index ~~~~~~

                ~result = []; // variable for get the advanced value

                get_advanced_2d_base: ~my_advanced_2d, 0, ~result; // get the advanced value at index 0
                print: ~result; // AB

                get_advanced_2d_base: ~my_advanced_2d, 2, ~result;
                print: ~result[0] + '0'; // 1
                print: ~result[1] + '0'; // 2

                get_advanced_2d_base: ~my_advanced_2d, 3, ~result;
                print: ~result; // Nothing will be printed (empty advanced value)

                // ~~~~~~ Change simple value ~~~~~~

                set_advanced_2d: ~my_advanced_2d, 0, 0, '1'; // change the first character of the string at index 0
                set_advanced_2d: ~my_advanced_2d, 3, 0, 'A'; // This advanced value is now not empty

                // ~~~~~~ Get simple value from advanced 2D ~~~~~~

                .result_simple = 0; // variable for get the simple value

                .result_simple = get_advanced_2d: ~my_advanced_2d, 0, 0; // get the first character of the string at index 0
                print: .result_simple; // 1

                .result_simple = get_advanced_2d: ~my_advanced_2d, 2, 0;
                print: .result_simple + '0'; // 1

                .result_simple = get_advanced_2d: ~my_advanced_2d, 3, 0;
                print: .result_simple; // A
            """,
            output='AB1211A',
            advanced_value_len=22,
        ),
        # --- smart_lib/smart_lib/advanced_number/readme.md ---
        Test(
            'smart_lib/smart_lib/advanced_number/readme.md:13 - Import this module',
            code=r"""
                import "advanced_number/long_int.sma";
            """,
            output='',
        ),
        # --- smart_lib/smart_lib/input/readme.md ---
        Test(
            'smart_lib/smart_lib/input/readme.md:18 - readkeys.sma',
            code=r"""
                import "input/readkeys.sma";

                ~my_string = "";

                // read the advanced value lenght (--advanced-len=...) character (len of string):
                readkeys: ~my_string, False;  // on ~my_string will be the input from keyword.

                print: ~my_string;


                // read while the caracter is not '\r' or advanced value lenght was read:
                readkeys: ~my_string, '\r';
                print: ~my_string;
            """,
            output='FIRST LINE INPUT     LINE2\nLINE INPUT     ',
            stdin_test='FIRST LINE INPUT     LINE2\r',
        ),
        Test(
            'smart_lib/smart_lib/input/readme.md:39 - readkeys.sma',
            code=r"""
                import "input/readkeys.sma";

                ~my_string = "THIS TEXT DONT REMOVE";
                readkeys: ~my_string, '\r';
                print: ~my_string; // if you press \r before the size of advanced value, you see the end of the string.
            """,
            output='12345\nEXT DONT REMOVE',
            stdin_test='12345\r',
        ),
        # --- smart_lib/smart_lib/memory/readme.md ---
        Test(
            'smart_lib/smart_lib/memory/readme.md:13 - Module memory.sma',
            code=r"""
                import "memory/memory.sma";
            """,
            output='',
        ),
        Test(
            'smart_lib/smart_lib/memory/readme.md:19 - Module memory.sma',
            code=r"""
                import "memory/memory.sma";
                .value = read_simple: 0x00, 0x00; // read the value at the address 0x0000

                print: .value;
            """,
            compile_only=True,
            compile_output='0400: A9 00 8D 00 02 A9 00 8D 01 02 A9 00 8D 02 02 A9 00 8D 03 02 A9 00 8D 04 02 A9 00 8D 05 02 A9 00 8D 06 02 A9 00 8D 07 02 A9 00 8D 08 02 A9 00 8D 09 02 A9 00 8D 0A 02 A9 00 8D 0B 02 A9 00 8D 0C 02 A9 00 8D 0D 02 A9 00 8D 0E 02 A9 00 8D 0F 02 A9 00 8D 10 02 A9 00 8D 11 02 A9 00 8D 12 02 A9 00 8D 13 02 A9 00 8D 14 02 A9 60 8D 15 02 A9 AD 8D 2B 02 A9 00 8D 2C 02 A9 00 8D 2D 02 A9 60 8D 2E 02 A9 00 8D 2F 02 A9 00 8D 30 02 A9 00 8D 31 02 A9 00 8D 32 02 A9 00 8D 33 02 A9 00 8D 34 02 A9 00 8D 35 02 A9 00 8D 36 02 A9 00 8D 37 02 A9 00 8D 38 02 A9 00 8D 39 02 A9 00 8D 3A 02 A9 00 8D 3B 02 A9 00 8D 3C 02 A9 00 8D 3D 02 A9 00 8D 3E 02 A9 00 8D 3F 02 A9 A9 8D 40 02 A9 00 8D 41 02 A9 8D 8D 42 02 A9 00 8D 43 02 A9 00 8D 44 02 A9 60 8D 45 02 A9 00 8D 46 02 A9 00 8D 47 02 A9 00 8D 48 02 A9 00 8D 49 02 A9 00 8D 4A 02 A9 00 8D 4B 02 A9 00 8D 4C 02 A9 00 8D 4D 02 A9 00 8D 4E 02 A9 00 8D 4F 02 A9 00 8D 50 02 A9 00 8D 51 02 A9 00 8D 52 02 A9 00 8D 53 02 A9 00 8D 54 02 A9 00 8D 55 02 A9 00 8D 56 02 A9 00 8D 57 02 20 E4 05 8D 5B 02 AD 5B 02 8D 5A 02 AD 5A 02 20 EF FF 00 AD 16 02 8D 00 02 AD 17 02 8D 01 02 AD 18 02 8D 02 02 AD 19 02 8D 03 02 AD 1A 02 8D 04 02 AD 1B 02 8D 05 02 AD 1C 02 8D 06 02 AD 1D 02 8D 07 02 AD 1E 02 8D 08 02 AD 1F 02 8D 09 02 AD 20 02 8D 0A 02 AD 21 02 8D 0B 02 AD 22 02 8D 0C 02 AD 23 02 8D 0D 02 AD 24 02 8D 0E 02 AD 25 02 8D 0F 02 AD 26 02 8D 10 02 AD 27 02 8D 11 02 AD 28 02 8D 12 02 AD 29 02 8D 13 02 AD 2A 02 8D 14 02 4C 00 02 60 AD 57 02 8D 2C 02 AD 56 02 8D 2D 02 AD 2B 02 8D 16 02 AD 2C 02 8D 17 02 AD 2D 02 8D 18 02 AD 2E 02 8D 19 02 AD 2F 02 8D 1A 02 AD 30 02 8D 1B 02 AD 31 02 8D 1C 02 AD 32 02 8D 1D 02 AD 33 02 8D 1E 02 AD 34 02 8D 1F 02 AD 35 02 8D 20 02 AD 36 02 8D 21 02 AD 37 02 8D 22 02 AD 38 02 8D 23 02 AD 39 02 8D 24 02 AD 3A 02 8D 25 02 AD 3B 02 8D 26 02 AD 3C 02 8D 27 02 AD 3D 02 8D 28 02 AD 3E 02 8D 29 02 AD 3F 02 8D 2A 02 20 62 05 8D 55 02 AD 55 02 60 AD 5A 02 8D 41 02 AD 59 02 8D 43 02 AD 58 02 8D 44 02 AD 40 02 8D 16 02 AD 41 02 8D 17 02 AD 42 02 8D 18 02 AD 43 02 8D 19 02 AD 44 02 8D 1A 02 AD 45 02 8D 1B 02 AD 46 02 8D 1C 02 AD 47 02 8D 1D 02 AD 48 02 8D 1E 02 AD 49 02 8D 1F 02 AD 4A 02 8D 20 02 AD 4B 02 8D 21 02 AD 4C 02 8D 22 02 AD 4D 02 8D 23 02 AD 4E 02 8D 24 02 AD 4F 02 8D 25 02 AD 50 02 8D 26 02 AD 51 02 8D 27 02 AD 52 02 8D 28 02 AD 53 02 8D 29 02 AD 54 02 8D 2A 02 20 62 05 60 ',
        ),
        Test(
            'smart_lib/smart_lib/memory/readme.md:26 - Module memory.sma',
            code=r"""
                import "memory/memory.sma";
                write_simple: 0x80, 0x00, 'A'; // write the value 'A' at the address 0x8000
            """,
            compile_only=True,
            compile_output='0400: A9 00 8D 00 02 A9 00 8D 01 02 A9 00 8D 02 02 A9 00 8D 03 02 A9 00 8D 04 02 A9 00 8D 05 02 A9 00 8D 06 02 A9 00 8D 07 02 A9 00 8D 08 02 A9 00 8D 09 02 A9 00 8D 0A 02 A9 00 8D 0B 02 A9 00 8D 0C 02 A9 00 8D 0D 02 A9 00 8D 0E 02 A9 00 8D 0F 02 A9 00 8D 10 02 A9 00 8D 11 02 A9 00 8D 12 02 A9 00 8D 13 02 A9 00 8D 14 02 A9 60 8D 15 02 A9 AD 8D 2B 02 A9 00 8D 2C 02 A9 00 8D 2D 02 A9 60 8D 2E 02 A9 00 8D 2F 02 A9 00 8D 30 02 A9 00 8D 31 02 A9 00 8D 32 02 A9 00 8D 33 02 A9 00 8D 34 02 A9 00 8D 35 02 A9 00 8D 36 02 A9 00 8D 37 02 A9 00 8D 38 02 A9 00 8D 39 02 A9 00 8D 3A 02 A9 00 8D 3B 02 A9 00 8D 3C 02 A9 00 8D 3D 02 A9 00 8D 3E 02 A9 00 8D 3F 02 A9 A9 8D 40 02 A9 00 8D 41 02 A9 8D 8D 42 02 A9 00 8D 43 02 A9 00 8D 44 02 A9 60 8D 45 02 A9 00 8D 46 02 A9 00 8D 47 02 A9 00 8D 48 02 A9 00 8D 49 02 A9 00 8D 4A 02 A9 00 8D 4B 02 A9 00 8D 4C 02 A9 00 8D 4D 02 A9 00 8D 4E 02 A9 00 8D 4F 02 A9 00 8D 50 02 A9 00 8D 51 02 A9 00 8D 52 02 A9 00 8D 53 02 A9 00 8D 54 02 A9 00 8D 55 02 A9 80 8D 58 02 A9 00 8D 59 02 A9 41 8D 5A 02 20 6E 06 00 AD 16 02 8D 00 02 AD 17 02 8D 01 02 AD 18 02 8D 02 02 AD 19 02 8D 03 02 AD 1A 02 8D 04 02 AD 1B 02 8D 05 02 AD 1C 02 8D 06 02 AD 1D 02 8D 07 02 AD 1E 02 8D 08 02 AD 1F 02 8D 09 02 AD 20 02 8D 0A 02 AD 21 02 8D 0B 02 AD 22 02 8D 0C 02 AD 23 02 8D 0D 02 AD 24 02 8D 0E 02 AD 25 02 8D 0F 02 AD 26 02 8D 10 02 AD 27 02 8D 11 02 AD 28 02 8D 12 02 AD 29 02 8D 13 02 AD 2A 02 8D 14 02 4C 00 02 60 AD 57 02 8D 2C 02 AD 56 02 8D 2D 02 AD 2B 02 8D 16 02 AD 2C 02 8D 17 02 AD 2D 02 8D 18 02 AD 2E 02 8D 19 02 AD 2F 02 8D 1A 02 AD 30 02 8D 1B 02 AD 31 02 8D 1C 02 AD 32 02 8D 1D 02 AD 33 02 8D 1E 02 AD 34 02 8D 1F 02 AD 35 02 8D 20 02 AD 36 02 8D 21 02 AD 37 02 8D 22 02 AD 38 02 8D 23 02 AD 39 02 8D 24 02 AD 3A 02 8D 25 02 AD 3B 02 8D 26 02 AD 3C 02 8D 27 02 AD 3D 02 8D 28 02 AD 3E 02 8D 29 02 AD 3F 02 8D 2A 02 20 58 05 8D 55 02 AD 55 02 60 AD 5A 02 8D 41 02 AD 59 02 8D 43 02 AD 58 02 8D 44 02 AD 40 02 8D 16 02 AD 41 02 8D 17 02 AD 42 02 8D 18 02 AD 43 02 8D 19 02 AD 44 02 8D 1A 02 AD 45 02 8D 1B 02 AD 46 02 8D 1C 02 AD 47 02 8D 1D 02 AD 48 02 8D 1E 02 AD 49 02 8D 1F 02 AD 4A 02 8D 20 02 AD 4B 02 8D 21 02 AD 4C 02 8D 22 02 AD 4D 02 8D 23 02 AD 4E 02 8D 24 02 AD 4F 02 8D 25 02 AD 50 02 8D 26 02 AD 51 02 8D 27 02 AD 52 02 8D 28 02 AD 53 02 8D 29 02 AD 54 02 8D 2A 02 20 58 05 60 ',
        ),
        Test(
            'smart_lib/smart_lib/memory/readme.md:39 - Module advanced_memory.sma',
            code=r"""
                import "memory/advanced_memory.sma";
            """,
            output='',
        ),
        Test(
            'smart_lib/smart_lib/memory/readme.md:45 - Module advanced_memory.sma',
            code=r"""
                import "memory/advanced_memory.sma";

                ~value = "";

                read_advanced: 0x00, 0x00, ~value; // read (the lenght of advanced value) bytes from 0x0000

                print: ~value;
            """,
            compile_only=True,
            compile_output='0400: A9 00 8D 00 02 A9 00 8D 01 02 A9 00 8D 02 02 A9 00 8D 03 02 A9 00 8D 04 02 A9 00 8D 05 02 A9 00 8D 06 02 A9 00 8D 07 02 A9 00 8D 08 02 A9 00 8D 09 02 A9 00 8D 0A 02 A9 00 8D 0B 02 A9 00 8D 0C 02 A9 00 8D 0D 02 A9 00 8D 0E 02 A9 00 8D 0F 02 A9 00 8D 10 02 A9 00 8D 11 02 A9 00 8D 12 02 A9 00 8D 13 02 A9 00 8D 14 02 A9 60 8D 15 02 A9 AD 8D 2B 02 A9 00 8D 2C 02 A9 00 8D 2D 02 A9 60 8D 2E 02 A9 00 8D 2F 02 A9 00 8D 30 02 A9 00 8D 31 02 A9 00 8D 32 02 A9 00 8D 33 02 A9 00 8D 34 02 A9 00 8D 35 02 A9 00 8D 36 02 A9 00 8D 37 02 A9 00 8D 38 02 A9 00 8D 39 02 A9 00 8D 3A 02 A9 00 8D 3B 02 A9 00 8D 3C 02 A9 00 8D 3D 02 A9 00 8D 3E 02 A9 00 8D 3F 02 A9 A9 8D 40 02 A9 00 8D 41 02 A9 8D 8D 42 02 A9 00 8D 43 02 A9 00 8D 44 02 A9 60 8D 45 02 A9 00 8D 46 02 A9 00 8D 47 02 A9 00 8D 48 02 A9 00 8D 49 02 A9 00 8D 4A 02 A9 00 8D 4B 02 A9 00 8D 4C 02 A9 00 8D 4D 02 A9 00 8D 4E 02 A9 00 8D 4F 02 A9 00 8D 50 02 A9 00 8D 51 02 A9 00 8D 52 02 A9 00 8D 53 02 A9 00 8D 54 02 A9 00 8D 55 02 A9 00 8D 5B 02 A9 00 8D 5C 02 A9 00 8D 5A 02 A9 00 8D 5B 02 A9 00 8D 5C 02 A9 00 8D 5D 02 A9 00 8D 5E 02 A9 00 8D 5F 02 A9 00 8D 60 02 A9 00 8D 61 02 A9 00 8D 62 02 A9 00 8D 63 02 A9 00 8D 64 02 A9 00 8D 65 02 A9 00 8D 66 02 A9 00 8D 67 02 A9 00 8D 68 02 A9 00 8D 69 02 A9 00 8D 6A 02 A9 00 8D 6B 02 A9 00 8D 6C 02 A9 00 8D 6D 02 A9 00 8D 6E 02 A9 00 8D 5D 02 A9 00 8D 5E 02 AD 5A 02 8D 5F 02 AD 5B 02 8D 60 02 AD 5C 02 8D 61 02 AD 5D 02 8D 62 02 AD 5E 02 8D 63 02 AD 5F 02 8D 64 02 AD 60 02 8D 65 02 AD 61 02 8D 66 02 AD 62 02 8D 67 02 AD 63 02 8D 68 02 AD 64 02 8D 69 02 AD 65 02 8D 6A 02 AD 66 02 8D 6B 02 AD 67 02 8D 6C 02 AD 68 02 8D 6D 02 AD 69 02 8D 6E 02 AD 6A 02 8D 6F 02 AD 6B 02 8D 70 02 AD 6C 02 8D 71 02 AD 6D 02 8D 72 02 AD 6E 02 8D 73 02 20 F0 08 AD 5F 02 8D 5A 02 AD 5A 02 8D 1B 00 AD 5B 02 8D 1C 00 AD 5C 02 8D 1D 00 AD 5D 02 8D 1E 00 AD 5E 02 8D 1F 00 AD 5F 02 8D 20 00 AD 60 02 8D 21 00 AD 61 02 8D 22 00 AD 62 02 8D 23 00 AD 63 02 8D 24 00 AD 64 02 8D 25 00 AD 65 02 8D 26 00 AD 66 02 8D 27 00 AD 67 02 8D 28 00 AD 68 02 8D 29 00 AD 69 02 8D 2A 00 AD 6A 02 8D 2B 00 AD 6B 02 8D 2C 00 AD 6C 02 8D 2D 00 AD 6D 02 8D 2E 00 AD 6E 02 8D 2F 00 AD 1B 00 20 EF FF AD 1C 00 20 EF FF AD 1D 00 20 EF FF AD 1E 00 20 EF FF AD 1F 00 20 EF FF AD 20 00 20 EF FF AD 21 00 20 EF FF AD 22 00 20 EF FF AD 23 00 20 EF FF AD 24 00 20 EF FF AD 25 00 20 EF FF AD 26 00 20 EF FF AD 27 00 20 EF FF AD 28 00 20 EF FF AD 29 00 20 EF FF AD 2A 00 20 EF FF AD 2B 00 20 EF FF AD 2C 00 20 EF FF AD 2D 00 20 EF FF AD 2E 00 20 EF FF AD 2F 00 20 EF FF 00 AD 16 02 8D 00 02 AD 17 02 8D 01 02 AD 18 02 8D 02 02 AD 19 02 8D 03 02 AD 1A 02 8D 04 02 AD 1B 02 8D 05 02 AD 1C 02 8D 06 02 AD 1D 02 8D 07 02 AD 1E 02 8D 08 02 AD 1F 02 8D 09 02 AD 20 02 8D 0A 02 AD 21 02 8D 0B 02 AD 22 02 8D 0C 02 AD 23 02 8D 0D 02 AD 24 02 8D 0E 02 AD 25 02 8D 0F 02 AD 26 02 8D 10 02 AD 27 02 8D 11 02 AD 28 02 8D 12 02 AD 29 02 8D 13 02 AD 2A 02 8D 14 02 4C 00 02 60 AD 57 02 8D 2C 02 AD 56 02 8D 2D 02 AD 2B 02 8D 16 02 AD 2C 02 8D 17 02 AD 2D 02 8D 18 02 AD 2E 02 8D 19 02 AD 2F 02 8D 1A 02 AD 30 02 8D 1B 02 AD 31 02 8D 1C 02 AD 32 02 8D 1D 02 AD 33 02 8D 1E 02 AD 34 02 8D 1F 02 AD 35 02 8D 20 02 AD 36 02 8D 21 02 AD 37 02 8D 22 02 AD 38 02 8D 23 02 AD 39 02 8D 24 02 AD 3A 02 8D 25 02 AD 3B 02 8D 26 02 AD 3C 02 8D 27 02 AD 3D 02 8D 28 02 AD 3E 02 8D 29 02 AD 3F 02 8D 2A 02 20 46 07 8D 55 02 AD 55 02 60 AD 5A 02 8D 41 02 AD 59 02 8D 43 02 AD 58 02 8D 44 02 AD 40 02 8D 16 02 AD 41 02 8D 17 02 AD 42 02 8D 18 02 AD 43 02 8D 19 02 AD 44 02 8D 1A 02 AD 45 02 8D 1B 02 AD 46 02 8D 1C 02 AD 47 02 8D 1D 02 AD 48 02 8D 1E 02 AD 49 02 8D 1F 02 AD 4A 02 8D 20 02 AD 4B 02 8D 21 02 AD 4C 02 8D 22 02 AD 4D 02 8D 23 02 AD 4E 02 8D 24 02 AD 4F 02 8D 25 02 AD 50 02 8D 26 02 AD 51 02 8D 27 02 AD 52 02 8D 28 02 AD 53 02 8D 29 02 AD 54 02 8D 2A 02 20 46 07 60 A9 00 8D 5C 02 AD 5C 02 C9 15 F0 04 A9 01 D0 02 A9 00 C9 00 D0 03 4C 47 09 AD 5D 02 8D 56 02 AD 5E 02 8D 57 02 20 C8 07 8D 8B 02 AD 8B 02 18 6D 5C 02 8D 5B 02 AD 5C 02 AA C9 15 90 0A A9 45 20 EF FF A9 49 4C 9A 09 AD 5B 02 9D 5F 02 AE 5C 02 E8 8E 5C 02 4C F5 08 60 A9 00 8D 5C 02 AD 5C 02 C9 15 F0 04 A9 01 D0 02 A9 00 C9 00 D0 03 4C 99 09 AD 74 02 8D 58 02 AD 75 02 18 6D 5C 02 8D 59 02 8D 03 00 AD 5C 02 AA C9 15 90 0A A9 45 20 EF FF A9 49 4C 9A 09 BD 76 02 8D 5A 02 20 5C 08 AE 5C 02 E8 8E 5C 02 4C 4D 09 60 20 EF FF 00 ',
        ),
        Test(
            'smart_lib/smart_lib/memory/readme.md:55 - Module advanced_memory.sma',
            code=r"""
                import "memory/advanced_memory.sma";
                write_advanced: 0x80, 0x00, "HELLO WORLD!";
            """,
            compile_only=True,
            compile_output='0400: A9 00 8D 00 02 A9 00 8D 01 02 A9 00 8D 02 02 A9 00 8D 03 02 A9 00 8D 04 02 A9 00 8D 05 02 A9 00 8D 06 02 A9 00 8D 07 02 A9 00 8D 08 02 A9 00 8D 09 02 A9 00 8D 0A 02 A9 00 8D 0B 02 A9 00 8D 0C 02 A9 00 8D 0D 02 A9 00 8D 0E 02 A9 00 8D 0F 02 A9 00 8D 10 02 A9 00 8D 11 02 A9 00 8D 12 02 A9 00 8D 13 02 A9 00 8D 14 02 A9 60 8D 15 02 A9 AD 8D 2B 02 A9 00 8D 2C 02 A9 00 8D 2D 02 A9 60 8D 2E 02 A9 00 8D 2F 02 A9 00 8D 30 02 A9 00 8D 31 02 A9 00 8D 32 02 A9 00 8D 33 02 A9 00 8D 34 02 A9 00 8D 35 02 A9 00 8D 36 02 A9 00 8D 37 02 A9 00 8D 38 02 A9 00 8D 39 02 A9 00 8D 3A 02 A9 00 8D 3B 02 A9 00 8D 3C 02 A9 00 8D 3D 02 A9 00 8D 3E 02 A9 00 8D 3F 02 A9 A9 8D 40 02 A9 00 8D 41 02 A9 8D 8D 42 02 A9 00 8D 43 02 A9 00 8D 44 02 A9 60 8D 45 02 A9 00 8D 46 02 A9 00 8D 47 02 A9 00 8D 48 02 A9 00 8D 49 02 A9 00 8D 4A 02 A9 00 8D 4B 02 A9 00 8D 4C 02 A9 00 8D 4D 02 A9 00 8D 4E 02 A9 00 8D 4F 02 A9 00 8D 50 02 A9 00 8D 51 02 A9 00 8D 52 02 A9 00 8D 53 02 A9 00 8D 54 02 A9 00 8D 55 02 A9 00 8D 5B 02 A9 00 8D 5C 02 A9 80 8D 74 02 A9 00 8D 75 02 A9 48 8D 76 02 A9 45 8D 77 02 A9 4C 8D 78 02 A9 4C 8D 79 02 A9 4F 8D 7A 02 A9 20 8D 7B 02 A9 57 8D 7C 02 A9 4F 8D 7D 02 A9 52 8D 7E 02 A9 4C 8D 7F 02 A9 44 8D 80 02 A9 21 8D 81 02 A9 00 8D 82 02 A9 00 8D 83 02 A9 00 8D 84 02 A9 00 8D 85 02 A9 00 8D 86 02 A9 00 8D 87 02 A9 00 8D 88 02 A9 00 8D 89 02 A9 00 8D 8A 02 20 C8 07 00 AD 16 02 8D 00 02 AD 17 02 8D 01 02 AD 18 02 8D 02 02 AD 19 02 8D 03 02 AD 1A 02 8D 04 02 AD 1B 02 8D 05 02 AD 1C 02 8D 06 02 AD 1D 02 8D 07 02 AD 1E 02 8D 08 02 AD 1F 02 8D 09 02 AD 20 02 8D 0A 02 AD 21 02 8D 0B 02 AD 22 02 8D 0C 02 AD 23 02 8D 0D 02 AD 24 02 8D 0E 02 AD 25 02 8D 0F 02 AD 26 02 8D 10 02 AD 27 02 8D 11 02 AD 28 02 8D 12 02 AD 29 02 8D 13 02 AD 2A 02 8D 14 02 4C 00 02 60 AD 57 02 8D 2C 02 AD 56 02 8D 2D 02 AD 2B 02 8D 16 02 AD 2C 02 8D 17 02 AD 2D 02 8D 18 02 AD 2E 02 8D 19 02 AD 2F 02 8D 1A 02 AD 30 02 8D 1B 02 AD 31 02 8D 1C 02 AD 32 02 8D 1D 02 AD 33 02 8D 1E 02 AD 34 02 8D 1F 02 AD 35 02 8D 20 02 AD 36 02 8D 21 02 AD 37 02 8D 22 02 AD 38 02 8D 23 02 AD 39 02 8D 24 02 AD 3A 02 8D 25 02 AD 3B 02 8D 26 02 AD 3C 02 8D 27 02 AD 3D 02 8D 28 02 AD 3E 02 8D 29 02 AD 3F 02 8D 2A 02 20 C6 05 8D 55 02 AD 55 02 60 AD 5A 02 8D 41 02 AD 59 02 8D 43 02 AD 58 02 8D 44 02 AD 40 02 8D 16 02 AD 41 02 8D 17 02 AD 42 02 8D 18 02 AD 43 02 8D 19 02 AD 44 02 8D 1A 02 AD 45 02 8D 1B 02 AD 46 02 8D 1C 02 AD 47 02 8D 1D 02 AD 48 02 8D 1E 02 AD 49 02 8D 1F 02 AD 4A 02 8D 20 02 AD 4B 02 8D 21 02 AD 4C 02 8D 22 02 AD 4D 02 8D 23 02 AD 4E 02 8D 24 02 AD 4F 02 8D 25 02 AD 50 02 8D 26 02 AD 51 02 8D 27 02 AD 52 02 8D 28 02 AD 53 02 8D 29 02 AD 54 02 8D 2A 02 20 C6 05 60 A9 00 8D 5C 02 AD 5C 02 C9 15 F0 04 A9 01 D0 02 A9 00 C9 00 D0 03 4C C7 07 AD 5D 02 8D 56 02 AD 5E 02 8D 57 02 20 48 06 8D 8B 02 AD 8B 02 18 6D 5C 02 8D 5B 02 AD 5C 02 AA C9 15 90 0A A9 45 20 EF FF A9 49 4C 1A 08 AD 5B 02 9D 5F 02 AE 5C 02 E8 8E 5C 02 4C 75 07 60 A9 00 8D 5C 02 AD 5C 02 C9 15 F0 04 A9 01 D0 02 A9 00 C9 00 D0 03 4C 19 08 AD 74 02 8D 58 02 AD 75 02 18 6D 5C 02 8D 59 02 8D 03 00 AD 5C 02 AA C9 15 90 0A A9 45 20 EF FF A9 49 4C 1A 08 BD 76 02 8D 5A 02 20 DC 06 AE 5C 02 E8 8E 5C 02 4C CD 07 60 20 EF FF 00 ',
        ),
        # --- smart_lib/smart_lib/screen_tool/readme.md ---
        Test(
            'smart_lib/smart_lib/screen_tool/readme.md:9 - Features & import',
            code=r"""
                import "screen_tool/screen_tool.sma";
            """,
            output='',
        ),
        # --- smart_lib/smart_lib/string/readme.md ---
        Test(
            'smart_lib/smart_lib/string/readme.md:13 - string.sma',
            code=r"""
                import "string/string.sma";
            """,
            output='',
        ),
        Test(
            'smart_lib/smart_lib/string/readme.md:21 - count: ~string, .char',
            code=r"""
                import "string/string.sma";

                ~my_string = "AAABBBB";

                .count_a = count: ~my_string, 'A';
                .count_b = count: ~my_string, 'B';

                // show the count as ASCII character:
                print: .count_a + '0';
                print: .count_b + '0';
            """,
            output='34',
        ),
        Test(
            'smart_lib/smart_lib/string/readme.md:38 - in: ~string, .char',
            code=r"""
                import "string/string.sma";

                ~my_string = "ABCD";

                .in_result = in: ~my_string, 'A';
                print: .in_result + '0';

                .in_result = in: ~my_string, '1';
                print: .in_result + '0';

                .in_result = in: ~my_string, 0; // True because 0 is on the string
                print: .in_result + '0';
            """,
            output='101',
        ),
        Test(
            'smart_lib/smart_lib/string/readme.md:57 - str_len: ~string',
            code=r"""
                import "string/string.sma";

                ~my_string = "ABCD";
                .len = str_len: ~my_string;
                print: .len + '0'; // 4

                ~my_string[-1] = 'A'; // the last index is not null byte
                .len = str_len: ~my_string; // (the lenght of advanced value, default is 21)
                print: .len + '0'; // print E because 21 + ASCII 0
            """,
            output='4E',
        ),
        Test(
            'smart_lib/smart_lib/string/readme.md:74 - convert.sma',
            code=r"""
                import "string/convert.sma";
            """,
            output='',
        ),
        # --- README.md ---
        Test(
            'README.md:315 - compiletime realloc',
            code=r"""
                .simple_value = 1;
                compiletime realloc .simple_value to ~advanced_value; // ERROR

                ~advanced_value = "HELLO";
                compiletime realloc ~advanced_value to .simple_value; // ERROR
            """,
            sucess=False
        ),
        Test(
            'README.md:365 - compiletime advanced min and compiletime advanced max',
            code=r"""
                // The default length is 21

                compiletime advanced min 10; // It is good
                compiletime advanced max 30; // It is good
                // Error:
                compiletime advanced min 30; // Error
                compiletime advanced max 15; // Error
            """,
            sucess=False
        ),
        Test(
            'README.md:447 - Increment and decrement variable',
            code=r"""
                .x = 0;
                ~str = "AAA";
                ~str[.x]++; // error
            """,
            sucess=False
        ),
        # --- README.md: function definition and call fragments ---
        Test(
            'README.md:894-902 - define and call a function',
            code=r"""
                def name_of_function{;
                    // function code
                }

                name_of_function:;
            """,
            output='',
        ),
        # --- smart_lib/smart_lib/screen_tool/readme.md: import and screen_clean fragments ---
        Test(
            'screen_tool lib - import and clear screen',
            code=r"""
                import "screen_tool/screen_tool.sma";

                screen_clean:;
            """,
            output='\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n',
        ),
    )

    INCREMENT_DECREMENT = (
        Test(
            "Simple increment",
            code="""
                .a = 0;
                .a++;
                print: .a + '0';
            """,
            output="1"
        ),
        Test(
            "Simple decrement",
            code="""
                .a = 10;
                .a--;
                print: .a + '0';
            """,
            output="9"
        ),
        Test(
            "Advanced decrement increment",
            code="""
                .i = 11;
                .i--;
                .i--;
                .i--;
                .i++;
                print: .i + '0';
            """,
            output="9"
        ),
        Test(
            "Increment / decrement in advanced variable",
            code="""
                ~str = "AB";
                ~str[0]++;
                print: ~str[0];
                ~str[0]--;
                print: ~str[0];

                ~str[1]--;
                print: ~str[1];
                ~str[1]++;
                print: ~str[1];
            """,
            output="BAAB"
        ),
        # --- error ---
        Test(
            "Sintaxe error on increment",
            code="""
                .++;
            """,
            sucess=False
        ),
        Test(
            "Increment/decrement advanced value",
            code="""
                ~str = "AAAA";
                ~str--;
                ~str++;
            """,
            sucess=False
        ),
        Test(
            "Increment/decrement advanced value on runtime index", # this test is actually sucess=False because not implemented. Succetible to change if the functionalyty is implemented.
            code="""
                .index = 1;
                ~str = "AAA";
                ~str[.index]++;
                ~str[.index]--;
                print: ~str;
            """,
            sucess=False
        )
    )

    TEST_OPERATION_ON_INDEX = (
        Test(
            "Operation on index on str - 1",
            code="""
                ~str = "";

                .a = 5;
                ~str[.a] = '2';

                ~str[.a - 1] = '1';

                ~str[.a + 1] = '3';

                ~str[.a / 2] = '0';

                ~str[.a * 2] = '4';

                print: ~str;
            """,
            output="01234" # if null byte on str, it is not print
        ),
        Test(
            "Operation on index on str - 2",
            code="""
                ~str = "ABCDEFGHIJKLMNOPQRST";

                .a = 5;
                print: ~str[.a];

                .b = ~str[.a - 1]; // 1 test for set on variable
                print: .b;

                print: ~str[.a + 1];

                print: ~str[.a / 2];

                print: ~str[.a * 2];
            """,
            output="FEGCK" # if null byte on str, it is not print
        )
    )

    TEST_COMPARATOR = (
        Test(
            "== test",
            code="""
                .a = 1;
                .b = 1;
                .c = 2;

                .comparator = .a == .b;
                print: .comparator + '0';

                .comparator = .a == .c;
                print: .comparator + '0';
            """,
            output="10"
        ),
        Test(
            ">= test",
            code="""
                .a = 1;
                .b = 2;
                .c = 3;

                .comparator = .a >= .b;
                print: .comparator + '0';

                .comparator = .b >= .a;
                print: .comparator + '0';

                .comparator = .c >= .b;
                print: .comparator + '0';

                .comparator = .c >= 3;
                print: .comparator + '0';
            """,
            output="0111"
        ),
        Test(
            "< test",
            code="""
                .a = 1;
                .b = 2;
                .c = 3;

                .comparator = .a < .b;
                print: .comparator + '0';

                .comparator = .b < .a;
                print: .comparator + '0';

                .comparator = .c < .b;
                print: .comparator + '0';

                .comparator = .c < 3;
                print: .comparator + '0';

                .comparator = 1 < 230;
                print: .comparator + '0';

                .comparator = 230 < 1;
                print: .comparator + '0';
            """,
            output="100010"
        ),
        Test(
            "!= test",
            code="""
                .a = 1;
                .b = 0;
                .c = 2;

                .comparator = .a != .b;
                print: .comparator + '0';

                .comparator = .a != .c;
                print: .comparator + '0';

                .comparator = .a != 1;
                print: .comparator + '0';
            """,
            output="110"
        ),
        # --- error ---
        Test(
            "Missing value on comparator - 1",
            code="""
                .a = 1 ==;
                .b = 1 >=;
                .c = 1 <;
                .d = 1 !=;
            """,
            sucess=False
        ),
        Test(
            "Missing value on comparator - 2",
            code="""
                .a = == 1;
                .b = >= 1;
                .c = < 1;
                .d = != 1;
            """,
            sucess=False
        )
    )

    SYNTAXE_ERROR_TEST = (  # this test have the same class Test but for test syntax error.
        Test(
            "Forget ';'",
            code='print: "TEST"\nprint: "ERROR"',
            compile_only=True,
            sucess=False
        ),
        Test(
            "Unclosed str",
            code="print: \"TEST",
            compile_only=True,
            sucess=False
        ),
        Test(
            "Bad char in str",
            code='print: "a"',
            compile_only=True,
            sucess=False
        ),
        Test(
            "Bad char in char",
            code="print: 'a'",
            compile_only=True,
            sucess=False
        ),
        Test(
            "Syntax error after str",
            code='print: "HELLO" error',
            compile_only=True,
            sucess=False
        ),
        Test(
            "Syntax error after char",
            code="print: 'A' error",
            compile_only=True,
            sucess=False
        ),
        Test(
            "Unclosed block",
            code="""
                if True{;
                    print: "ERROR";
            """,
            compile_only=True,
            sucess=False
        )
    )

    BOOLEAN_TEST = (
        Test(
            "Simple boolean",
            code="""
                .a = True;
                .b = False;

                print: .a + '0';
                print: .b + '0';

                print: True + '0';
                print: False + '0';
            """,
            output="1010"
        ),
        Test(
            "Boolean comparison",
            code="""
                .a = True;
                .b = False;

                .comparaison1 = .a == .b;
                print: .comparaison1 + '0';

                .comparaison2 = .a == True;
                print: .comparaison2 + '0';

                .comparaison3 = .b == False;
                print: .comparaison3 + '0';

                .comparaison4 = True == 1;
                print: .comparaison4 + '0';

                .comparaison5 = False == 0;
                print: .comparaison5 + '0';

                .comparaison6 = True == False;
                print: .comparaison6 + '0';
            """,
            output="011110"
        ),
        Test(
            "Boolean if",
            code="""
                .a = True;
                if .a{;
                    print: "IF TEST";
                }
                else{;
                    print: "ERROR";
                }
            """,
            output="IF TEST"
        )
    )

    TEST_INT_HEX = (
        Test(
            "Simple int and hex",
            code="""
                .a = 65;
                .b = 0x41;

                print: .a;
                print: .b;
            """,
            output="AA"
        ),
        # ---- test error ----
        Test(
            "Value too big (int)",
            code=".a = 300;",
            sucess=False
        ),
        Test(
            "Value too big (hex)",
            code=".a = 0x300;",
            sucess=False
        ),
        Test(
            "Bad hex value",
            code=".a = 0xG;",
            sucess=False
        )
    )

    TEST_CHAR = (
        Test(
            "Simple char",
            code="print: 'A';",
            output="A"
        ),
        Test(
            "Char in variables",
            code="""
                .a = 'A';
                print: .a;

                .b = 'B';
                print: .b;
            """,
            output="AB"
        ),
        # ----- error
        Test(
            "Char not autorize",
            code=".a = 'a'",
            sucess=False
        ),
        Test(
            "Bad len char",
            code=".a = 'AA'",
            sucess=False
        )
    )

    ADVANCED_VALUE_TEST = (
        Test(
            "Simple str",
            code="""
                ~a = "STRING";
                print: ~a;

                print: "STRING2";
            """,
            output="STRINGSTRING2"
        ),
        Test(
            "Simple list",
            code="""
                ~a = ['A', 'B', 'C'];
                print: ~a;

                print: ['1', '2', '3'];
            """,
            output="ABC123"
        ),
        Test(
            "Empty list",
            code="""
                ~l = [];

                print: "OK";

                ~l[0] = 'A';
                print: ~l;
            """,
            output="OKA"
        ),
        Test(
            "F-string test",
            code="""
                ~str1 = F"AA{65}AA{'@'}";
                print: ~str1;

                .a = 'A';
                .b = '1';
                .c = 64;

                ~str2 = F"NEW FSTR{.a}{.b}{.c}";
                print: ~str2;
                """,
            output="AAAAA@NEW FSTRA1@"
        ),
        Test(
            "List with var",
            code="""
                .a = 'A';
                .b = 'B';
                .c = 'C';

                ~list1 = [.a, .b, .c];
                print: ~list1;

                ~list2 = [.a, '1', .b, '2', .c, '3'];
                print: ~list2;
            """,
            output="ABCA1B2C3"
        ),
        Test(
            "Index on str",
            code="""
                ~str1 = "STRING";
                print: ~str1[0];
                print: ~str1[3];

                print: ~str1[-16];

                .a = 1;
                print: ~str1[.a];
            """,
            output="SIGT"
        ),
        Test(
            "Index on list",
            code="""
                ~list1 = ['A', 'B', 'C'];
                print: ~list1[0];
                print: ~list1[2];

                .a = 1;
                print: ~list1[.a];

                print: ~list1[-19];
            """,
            output="ACBC"
        ),
        Test(
            "Str an list comparison",
            code="""
                ~str1 = "STRING";
                ~list1 = ['S', 'T', 'R', 'I', 'N', 'G'];
                print: ~str1 == ~list1;"""
        ),
        # ---- error ----
        Test(
            "Str not in advanced var",
            code='.a = "STRING";',
            sucess=False
        ),
        Test(
            "Simple value in advanced var",
            code="~a = 1;",
            sucess=False
        )
    )

    ESCAPE_CHARACTER = (
        Test(
            "Escape character on char",
            code=r"""
                .a = '\r';  // on the emulator it will replace by `\n`
                print: .a;

                .b = '\'';
                print: .b;

                .c = '\"';
                print: .c;

                .d = '\\';
                print: .d;

                .e = '"';   // not a escape char but for test
                print: .e;
            """,
            output="\n'\"\\\""
        ),
        Test(
            "Escape character on str",
            code=r"""
                ~a = "AA\rAA";  // on the emulator it will replace by `\n`
                print: ~a;

                ~b = "BB\'BB";
                print: ~b;

                ~c = "CC\"CC";
                print: ~c;

                ~d = "DD\\DD";
                print: ~d;

                ~e = "EE'EE";   // not a escape char but for test
                print: ~e;
            """,
            output="AA\nAABB'BBCC\"CCDD\\DDEE'EE"
        ),
        Test(
            "Some escape characters in str",
            code=r"""
                ~a = "\r\'\"\\";
                print: ~a;
            """,
            output="\n'\"\\"    # careful: the \r on emulator is replace by \n
        ),
        Test(
            "Escape character escaped at the end of str",
            code=r"""
                ~a = "AA\\";
                print: ~a;
            """,
            output="AA\\"
        )
    )

    REGISTER_TESTS = (
        Test(
            "Accumulator A test",
            code="""
                A = 65;
                print: A;

                A = '0';
                print: A;
            """,
            output="A0"
        ),
        Test(
            "Register X and Y test",    # this test can't have output because X and Y are not printable
            code="""
                X = 1;
                Y = 2;
            """,
            output=""
        ),
        # ---- error ----
        Test(
            "Print X test",
            code="print: X;",
            sucess=False
        ),
        Test(
            "Print Y test",
            code="print: Y;",
            sucess=False
        ),
        Test(
            "Set advanced var on A",
            code='A = "STR";',
            sucess=False
        ),
        Test(
            "Set advanced var on X",
            code='X = "STR";',
            sucess=False
        ),
        Test(
            "Set advanced var on Y",
            code='Y = "STR";',
            sucess=False
        )
    )

    GOTO_TEST = (
        Test(
            "Goto test 1",
            code="""
                goto: label1;
                print: "ERROR";
                #label1;
                print: "GOTO TEST 1";
            """,
            output="GOTO TEST 1"
        ),
        Test(
            "Advanced Goto test",
            code="""
                goto: label;

                // this code are susceptible to move address
                if True{;
                    print: "ERROR";
                }
                else {;
                    A = 65;
                }

                while False{;
                    print: 'E';
                }

                #label;
                print: "GOTO TEST 2";
            """,
            output="GOTO TEST 2"
        ),
        # ---- error ----
        Test(
            "Goto label not found",
            code="""
                goto: label_not_found;
                print: "ERROR";
            """,
            sucess=False
        )
    )

    TESTS = (
        Test(
            "Test print",
            code='print: "PRINT TEST";',
            output="PRINT TEST"
        ),
        Test(
            "Variable test",
            code="""
                .a = 'A';
                .b = 'B';
                print: .a;
                print: .b;

                .a = .b;
                print: .a;
                .b = 64;
                print: .b;
            """,
            output="ABB@"
        ),
        Test(
            "Input test",
            code=".i = input:;print: .i;",
            stdin_test="A",
            output="A"
        ),
        Test(
            "If test",
            code="""
                if True{;
                    print: "IF TEST";
                }
                else{;
                    print: "ERROR";
                }

                .a = True == False;
                if .a{;
                    print: "ERROR";
                } elif .a == False{;
                    print: "ELIF TEST";
                }

                .b = 10;
                if .b == 9{;
                    print: "ERROR";
                } elif .b == 11{;
                    print: "ERROR";
                }
                else{;
                    print: "ELSE TEST";
                }
            """,
            output="IF TESTELIF TESTELSE TEST"
        ),
    Test(
        "while test",
        code="""
            while True{;
                print: "TEST WHILE";
                break;
            }
            .a = True;
            while .a{;
                print: "TEST WHILE 2";
                .a = False;
            }
        """,
        output="TEST WHILETEST WHILE 2"
    ),
    Test(
        "string test",
        code="""
            ~a = "STRING";
            print: ~a;

            if ~a == "STRING"{;
                print: "OK";
            }

            ~b = "STRING2";
            if ~a == ~b{;
                print: "ERROR";
            }
            else{;
                print: "OK2";
            }

            ~c = "ABC";

            print: ~c[0];

            .d = 1;
            print: ~c[.d];

            ~c[0] = '@';

            print: ~c;
        """,
        output="STRINGOKOK2AB@BC"
    ),
    Test(
        "quit test",
        code="""
            print: "OK";
            quit:;
            print: 'E';
        """,
        output="OK"
        ),
        Test(
            "Different representation of simple value",
            code="""
                print: 'A' + 1 + True;
            """,
            output="C"
        ),
        Test(
            "Compare simple and advanced value error",
            code="""
                .bool = 1 == "STRING";
                .bool = l10 == 10;
                print: "ERROR";
            """,
            sucess=False
        ),
        Test(
            "Long int test",
            code="""
                ~my_long_int = l98794612316549;
                if ~my_long_int == l98794612316549 {;
                    print: "THE LONG INT IS GOOD!";
                }
            """,
            output="THE LONG INT IS GOOD!"
        ),
        Test(
            "Simple comparator",
            code="""
                .a = "ABC" == "ABC";
                print: .a + '0';
                .b = l1649 == l1649;
                print: .b + '0';
                .c = 10 == 10;
                print: .c + '0';
                .d = 'A' == 65;
                print: .d + '0';
            """,
            output="1111"
        ),
        Test(
            "Long int addition",
            code="""
                import "advanced_number/long_int.sma";
                ~result = l20000 l+ l1000;
                if ~result == l21000{;
                    print: "THE RESULT IS GOOD!";
                }
            """,
            output="THE RESULT IS GOOD!"
        ),
        Test(
            "Import advanced number lib long int",
            code='import "advanced_number/long_int.sma";print: "OK";',
            output="OK"
        ),
        Test(
            "Long int substraction",
            code="""
                import "advanced_number/long_int.sma";
                ~result = l20000 l_ l1000;
                if ~result == l19000{;
                    print: "THE RESULT IS GOOD!";
                }
            """,
            output="THE RESULT IS GOOD!"
        )
    )

    IF_TEST = (
        Test(
            "Simple if test",
            code="""
                .a = True;
                if .a{;
                    print: "OK";
                }

                if True{;
                    print: "OK2";
                }

                .b = False;
                if .b{;
                    print: "ERROR";
                }

                if False{;
                    print: "ERROR2";
                }
            """,
            output="OKOK2"
        ),
        Test(
            "Condition test",
            code="""
                .a = True;
                if .a == True{;
                    print: "OK";
                }

                if .a == False{;
                    print: "ERROR";
                }

                .b = 'A';

                if .b == 'A'{;
                    print: "OK2";
                }
                if .b == 'B'{;
                    print: "ERROR2";
                }
            """,
            output="OKOK2"
        ),
        Test(
            "Else test",
            code="""
                .a = False;
                if .a{;
                    print: "ERROR";
                }
                else{;
                    print: "OK";
                }

                .b = True;
                if .b{;
                    print: "OK2";
                }
                else{;
                    print: "ERROR2";
                }
            """,
            output="OKOK2",
        ),
        Test(
            "Elif test",
            code="""
                .a = False;
                .b = True;

                if .a{;
                    print: "ERROR";
                }
                elif .b{;
                    print: "OK";
                }
                else{;
                    print: "ERROR2";
                }

                if False{;
                    print: "ERROR3";
                }
                elif False{;
                    print: "ERROR4";
                }
                elif True{;
                    print: "OK2";
                }
                else{;
                    print: "ERROR5";
                }
            """,
            output="OKOK2"
        ),
        Test(
            "Advanced structure condition",
            code="""
                .a = True;
                .b = False;

                if True{;
                    print: "OK";

                    if .a{;
                        print: "OK2";

                        if .b{;
                            print: "ERROR";
                        }
                        else{;
                            print: "OK3";

                            if False{;
                                print: "ERROR2";
                            }
                            elif False{;
                                print: "ERROR3";
                            }
                            else{;
                                print: "OK4";
                            }
                        }
                    }
                    else{;
                        print: "ERROR";
                    }
                }
            """,
            output="OKOK2OK3OK4"
        ),
        # ---- error ----
        Test(
            "Else without if",
            code="""
                else{;
                    print: "ERROR";
                }
            """,
            sucess=False
        ),
        Test(
            "Elif without if",
            code="""
                elif True{;
                    print: "ERROR";
                }
            """,
            sucess=False
        )
    )

    FOR_TEST = (
        Test(
            "Simple for test",
            code="""
                for .i in |0|10|1| {;
                    print: '0' + .i;
                }
                print: "OK";
            """,
            output="0123456789OK"
        ),
        Test(
            "For without counter",
            code="""
                for _ in |0|5|1| {;
                    print: 'A';
                }
                print: "OK";
            """,
            output="AAAAAOK"
        ),
        Test(
            "For with break",
            code="""
                for .i in |0|10|1| {;
                    print: '0' + .i;
                    if .i == 5{;
                        break;
                    }
                }
                print: "OK";
            """,
            output="012345OK"
        ),
        Test(
            "For with continue",
            code="""
                for .i in |0|10|1| {;
                    print: '0' + .i;
                    continue;
                    print: "ERROR";
                }
                print: "OK";
            """,
            output="0123456789OK"
        ),
        Test(
            "For with start > end",
            code="""
                for .i in |10|5|1| {;   // the counter go to 255 and restart to 0, and go to 5
                    print: .i;
                }
                print: "OK";
            """,
            output="\n\n !\"#$%'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_ABCDEFGHIJKLMNOPQRSTUVWXYZOK"
        ),
        # ---- advanced value ----
        Test(
            "Advanced value in for - 1",
            code="""
                ~string = "ABCDEFG";

                for .char in ~string {;
                    print: .char;
                }

                print: "OK";
            """,
            output="ABCDEFGOK"
        ),
        Test(
            "Advanced value in for - 2",
            code="""
                ~a = "AABCDABA";

                .counter = 0;

                for .char in ~a {;
                    if .char == 'A' {;
                            .counter = .counter + 1;
                        }
                    }

                print: "NUMBER OF A FIND IS ";
                print: '0' + .counter;
            """,
            output="NUMBER OF A FIND IS 4"
        ),
        Test(
            "Edit variable for iteration in for",
            code="""
                for .i in |0|10|1| {;
                    .i = 'A';
                    print: .i;
                }
                print: "OK";
            """,
            output="AAAAAAAAAAOK"
        ),
        Test(
            "Edit variable for iteration in for with advanced value",
            code="""
                ~string = "ABCDEFG";
                for .char in ~string {;
                    .char = 'A';
                    print: .char;
                }
            """,
            output="A" * 21 # because the string have a length of 21
        ),
        # ---- error ----
        Test(
            "For syntax error",
            code="""
                for in |0|10|1| {;
                    print: "ERROR";
                }
            """,
            sucess=False
        ),
        Test(
            "For with bad start end step",
            code="""
                for .i in |0|10|0 {;
                    print: "ERROR";
                }
            """,
            sucess=False
        ),
        Test(
            "For without block",
            code="""
                for .i in |0|10|1|;
                    print: "ERROR";
            """,
            sucess=False
        ),
        Test(
            "Immediate advanced value in for",
            code="""
                for .char in "STRING" {;
                    print: "ERROR";
                }
            """,
            sucess=False
        ),
        Test(
            "Variable on for loop already exist",
            code="""
                .i = 0;
                for .i in |0|10|1| {;
                    print: "ERROR";
                }
            """,
            sucess=False
        )
    )

    WHILE_TEST = (      # warning in this test, because while can be infinite...
        #Test(
        #    "While True",
        #    code="""
        #        while True{;
        #            print: 'A';
        #        }
        #    """,
        #),
        Test(
            "Simple while test",
            code="""
                .i = 0;
                .loop = True;
                while .loop {;
                    .i = .i + 1;
                    if .i == 5{;
                        .loop = False;
                    }
                    print: '0' + .i;
                }
            """,
            output="12345",
        ),
        Test(
            "Break in while",
            code="""
                while True{;
                    print: "TEST";
                    break;
                }
            """,
            output="TEST",
        ),
        Test(
            "Continue in while",
            code="""
                .a = True;

                while .a{;
                    .a = False;
                    print: "TEST1";
                    continue;
                    print: "ERROR";
                }
            """,
            output="TEST1",
        )
    )

    MATH_TEST = (
        # addition test ---
        Test(
            "Simple addition test",
            code="print: 65+1;",
            output="B"
        ),
        Test(
            "char addition test",
            code="print: 'A'+1;print: '!' + '#';",
            output="BD"
        ),
        # substraction test ---
        Test(
            "Simple substraction test",
            code="print: 65-1;",
            output="@"
        ),
        Test(
            "char substraction test",
            code="print: 'A'-1;",
            output="@"
        ),
        Test(
            "Substraction with multiple ignored signs",
            code='print: --65-1;print: "ERROR";',
            output="",
            sucess=False
        ),
        # multiplication test ---
        Test(
            "Simple multiplication test",
            code="print: 13*5;", # 13 * 5 = 65 'A'
            output="A"
        ),
        Test(
            "char multiplication test",
            code="print: '!'*2;", # 33 * 2 = 66 'B'
            output="B"
        ),
        # division test ---
        Test(
            "Simple division test",
            code="print: 130/2;", # 130 / 2 = 65 'A'
            output="A"
        ),
        Test(
            "char division test",
            code="print: 'Z'/2;", # 90 / 2 = 45 '-'
            output="-"
        ),
        # advanced test ---
        Test(
            "Different operation test", # warning: smart do operation in order, not priority
            code="""
                print: 65+3-2/2;
                print: 80+3-2/4*3;
            """,
            output="!<"
        ),
        Test(
            "Math operation with variable",
            code="""
                .a = 1;
                .b = 2;
                .c = 3;
                .d = 10;
                .e = 'A';

                print: .a + 'A';
                print: .b + 'A';
                print: 'A' - .c;
                print: .e + .a;
                print: .c * .d + .d;
                .x = .d / .b;
                print: .x + .e;
            """,
            output="BC>B(F"
        )
    )

    RUNTIME_ERROR_TEST = (
        Test(
            "Error keyword test",
            code="""
                print: "OK";
                error 'A';
                print: "KO";
            """,
            output="OKEA"
        ),
        Test(
            "Error keyword with variable",
            code="""
                .code_e = 'B';
                error .code_e;
                print: "KO";
            """,
            output="EB"
        ),
        Test(
            "Division by zero test",
            code="""
                .a = 1;
                .b = 0;
                .c = .a / .b;
                print: "KO";
            """,
            output="E/"
        ),
        Test(
            "Index error test",
            code="""
                .index = 30;
                ~str = "TEST";
                print: ~str[.index];
            """,
            output="EI"
        )
    )

    MODULES_TEST = (
        ModuleTest(
            "Simple module test",
            code_modules=[
                (
                    "test.sma",
                    'import "test/module1.sma";'
                ),
                (
                    "module1.sma",
                    'print: "MODULE TEST";'
                )
            ],
            output="MODULE TEST"
        ),
        ModuleTest(
            "Get function and var from module",
            code_modules=[
                (
                    "test.sma",
                    """
                    import "test/module2.sma";

                    function:;
                    print: .var1;
                    print: ~var2;

                    print: "OK";
                    """
                ),
                (
                    "module2.sma",
                    """
                    def function{;
                        print: "FUNCTION TEST";
                    }

                    .var1 = 'A';
                    ~var2 = "STRING";
                    """
                )
            ],
            output="FUNCTION TESTASTRINGOK"
        ),
        ModuleTest(
            "Recursive import",
            code_modules=[
                (
                    "test.sma",
                    """
                    import "test/module1.sma";

                    print: .var1;
                    print: .var2;
                    func:;
                    """
                ),
                (
                    "module1.sma",
                    """
                    import "test/module2.sma";

                    .var1 = 'A';
                    """
                ),
                (
                    "module2.sma",
                    """
                    .var2 = 'B';

                    def func{;
                        print: "MODULE2";
                    }
                    """
                ),
            ],
            output="ABMODULE2"
        ),
        ModuleTest(
            "For loop on module",
            code_modules=[
                (
                    "test.sma",
                    """
                        import "test/test2.sma";
                        f:;
                    """
                ),
                (
                    "test2.sma",
                    """
                        def f{;
                            for .i in |'A'|'Z'+1|1| {;
                                print: .i;
                            }
                        }
                    """
                )
            ],
            output="ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        ),
        # test error with modules:
        ModuleTest(
            "Module not found test",
            code_modules=[
                (
                    "test.sma",
                    'import "test/module_not_found.sma";'
                )
            ],
            sucess=False
        ),
        ModuleTest(
            "Module with error",
            code_modules=[
                (
                    "test.sma",
                    'import "test/module_error.sma";'
                ),
                (
                    "module_error.sma",
                    'print: "ERROR' # intentional syntax error
                )
            ],
            sucess=False
        ),
        ModuleTest(
            "Function with variable on module",
            code_modules=[
                (
                    "test.sma",
                    """
                        import "test/module_func.sma";

                        ~str = "STRING";
                        f:;
                        print: ~str;

                    """
                ),
                (
                    "module_func.sma",
                    """
                        def f{;
                            print: "FUNCTION MODULE";
                            .a = 'A';
                            print: .a;
                        }
                    """
                )
            ],
            output="FUNCTION MODULEASTRING"
        ),
        ModuleTest(
            "Function with variable on module - 2", # on this test, press only A
            code_modules=[
                (
                    "test.sma",
                    """
                        import "test/readkeys.sma";
                        ~str = "STRING";

                        readkeys: ~str, False;

                        print: ~str;

                    """
               ),
               (
                    "readkeys.sma",
                    """
                        def readkeys: *~line, .end {;
                            .counter = 0;
                            while .counter != 21 {;
                                ~line[.counter] = input:;

                                if ~line[.counter] == .end {;
                                    break;
                                }

                                .counter++;
                            }
                        }
                    """
               )
           ],
           output="A" * 21,
           stdin_test="A" * 21
        ),

        ModuleTest(
            "Self import test",
            code_modules=[
                (
                   "test.sma",
                   'import "test/test.sma";'
               )
           ],
           sucess=False,
           no_log=True
        )
    )

    FUNCTION_TEST = (
        Test(
            "Simple function test",
            code="""
                def f{;
                    print: "OK";
                }

                f:;
            """,
            output="OK"
        ),
        Test(
            "Var in function",
            code="""
                .a = 0;
                ~b = "";

                def f{;
                    .a = 'A';
                    ~b = "STRING";
                }
                f:;

                print: .a;
                print: ~b;
            """,
            output="ASTRING"
        ),
        Test(
            "Call function in function",    # this test don't do recursive function...
            code="""
                def f1{;
                    print: "F1";
                    f2:;
                }

                def f2{;
                    print: "F2";
                    f3:;
                }

                def f3{;
                    print: "F3";
                }

                f1:;
                print: "OK";
            """,
            output="F1F2F3OK"
        ),
        Test(
            "Return-function simple",
            code="""
                def f{;
                    print: "F";
                    return 'A';
                }

                .a = f:;
                print: .a;
                print: "OK";
            """,
            output="FAOK"
        ),
        Test(
            "Recursive function",
            code="""
                .n = 3;
                .r = 1;

                def factoriel{;
                    if .n == 1 {;
                        print: "OK";
                        }
                    else {;
                        .r = .r * .n;
                        .n = .n - 1;

                        factoriel:;
                        }

                    }

                factoriel:;
                print: '0' + .r;
            """,
            output="OK6"
        ),
        Test(
            "Return function with advanced value parameters",
            code="""
                def f: ~arg1{;
                print: ~arg1;
                return 1;
            }
            .x = f: "STR";
            """,
            output="STR"
        ),
        Test(
            "Advanced return function",
            code="""
                def f1{;
                    print: "F1";
                    return 'A';
                }

                def f2{;
                    print: "F2";
                    return f1:;
                }

                print: f2: + 1;
                print: 1 + f1:;
                print: "OK";
            """,
            output="F2F1BF1BOK"
        ),
        Test(
            "Function with parameters",
            code="""
                def f: .x {;
                    print: .x;
                }

                f: 'A';
                f: 'B';

                print: "OK";
            """,
            output="ABOK"
        ),
        Test(
            "Function with some parameters",
            code="""
                def f: .x, ~string, .a {;
                    print: .x;
                    print: ~string;
                    print: .x + .a;
                    print: .a + 65;
                }

                f: 'A', "STRING", 1;
                f: 'B', "STRING2", 2;
                print: "OK";
            """,
            output="ASTRINGBBBSTRING2DCOK"
        ),
        Test(
            "Function with parameter and return",
            code="""
                def sum: .a, .b {;
                    return .a + .b;
                }

                .x = sum: 'A', 1;
                print: .x;
                .y = sum: 2, 'B';
                print: .y;
                print: "OK";
            """,
            output="BDOK"
        ),
        # --- error ---
        Test(
            "Function with bad parameters 1",
            code="""
                def f {;
                    print: "ERROR";
                }

                f: 1;
            """,
            sucess=False
        ),
        Test(
            "Function with bad parameters 2",
            code="""
                def f: .x {;
                    print: "ERROR";
                }

                f:;
            """,
            sucess=False
        ),
        Test(
            "Invalid syntax with parameters 1",
            code="""
                def f .a {;
                    print: "ERROR";
                }
            """,
            sucess=False
        ),
        Test(
            "Invalid syntax with parameters 2",
            code="""
                def f: .a, {;
                    print: "ERROR";
                }
            """,
            sucess=False
        ),
        Test(
            "Invalid syntax with parameters 3",
            code="""
                def f: error {;
                    print: "ERROR";
                }
            """,
            sucess=False
        ),
        Test(
            "Parameter of function with smae name as variable error",
            code="""
                .a = 0;

                def f: .a {;
                    print: "ERROR";
                }

                print: "ERROR";
            """,
            sucess=False
        )
    )

    OPTIMIZE_TEST = (
        Test(
            "Simple optimize test",
            code="""
                compiletime define PRINT_INT to print: '0' +;
                .a = 1 + 1;
                .b = 2 - 1;
                .c = 4 * 2;
                .d = 18 / 2;
                .e = 10 % 2;

                .x = .a + .b; // this expression can't be optimized.

                PRINT_INT .a;
                PRINT_INT .b;
                PRINT_INT .c;
                PRINT_INT .d;
                PRINT_INT .e;

                PRINT_INT .x;
            """,
            output="218903",
            optimize_mode = True
        ),
        Test(
            "Modulo by 256 on optimize",
            code="""
                compiletime define PRINT_INT to print: '0' +;

                .a = 255+1; // 0
                .b = 255+2; // 1
                .c = 0 - 1; // 255
                .d = 0 - 190; // 66 'B'
                .e = 200 * 2; // 144

                PRINT_INT .a;
                PRINT_INT .b;
                print: .c;
                print: .d;
                print: .e;
            """,
            output="01B",
            optimize_mode=True
        ),
        Test(
            "Value over 256 with optimize",
            code="""
                .x = 256; // work only on optimize mode.
                .y = 300; // 300%256 = 44

                print: .x + '0';
                print: .y; // ASCII 44 = ','
            """,
            output="0,",
            optimize_mode=True
        ),
        Test(
            "Value over 256 without optimize",
            code="""
                .x = 256; // work only on optimize mode.
                .y = 300; // 300%256 = 44

                print: .x + '0';
                print: .y; // ASCII 44 = ','
            """,
            output="0,",
            sucess=False
        ),

    )

    COMPILETIME_TEST = (  #test for the compiletime keyword
        # define
        Test(
            "Define test",
            code="""
                compiletime define VALUE to 'A';
                print: VALUE;
            """,
            output="A"
        ),
        Test(
            "Define test for code",
            code="""
                compiletime define PRINT_A to print: 'A';
                PRINT_A;
            """,
            output="A"
        ),
        Test(
            "Redefine test",
            code="""
                compiletime define VALUE to 'A';
                print: VALUE;
                compiletime define VALUE to 'B';
                print: VALUE;
            """,
            output="AB"
        ),
        # debug mode
        Test(
            "Debug mode test",
            code="""
                compiletime debug True;

                .a = 'A';
                .é = 'B';   // set a character not printable (é)

                print: "OK";
            """,
            output=".A = 'A'\n.? = 'B'\nPRINT: \"OK\"\nOK"
        ),
        Test(
            "Debug mode with remove",
            code="""
                compiletime debug True;

                .a = 'A';
                ~b = "STRING";

                compiletime debug False;

                print: "OK";

                compiletime debug True;

                .c = 'C';

                compiletime debug False;

                print: "OK2";
            """,
            output=""".A = 'A'
?B = "STRING"
COMPILETIME DEBUG FALSE
OK.C = 'C'
COMPILETIME DEBUG FALSE
OK2"""
        ),
        # realloc
        Test(
            "Simple realloc test",
            code="""
                .a = 'A';
                compiletime realloc .a to .b;
                print: .b;
            """,
            output="A"
        ),
        Test(
            "Advanced value realloc",
            code="""
                ~a = "STRING";
                compiletime realloc ~a to ~b;
                print: ~b;
            """,
            output="STRING"
        ),
        Test(
            "Some realloc test",
            code="""
                .a = 'A';
                print: .a;
                compiletime realloc .a to .b;
                print: .b;
                compiletime realloc .b to .c;
                print: .c;
            """,
            output="AAA"
        ),
        Test(
            "Some advanced value realloc",
            code="""
                ~a = "STRING";
                print: ~a;
                compiletime realloc ~a to ~b;
                print: ~b;
                compiletime realloc ~b to ~c;
                print: ~c;
            """,
            output="STRINGSTRINGSTRING"
        ),
        # log
        Test(       # on log test, the log output can't be verrified...
            "Compiletime log test",
            code="""
                compiletime log "This is a log test for compiletime";
                print: "OK";
            """,
            output="OK"
        ),
        # thread
        Test(
            "Compiletime killthread",
            code="""
                thread nostack {;
                    while True{;
                        print: "A";
                    }
                }

                for .i in |0|10|1| {;
                    print: .i + '0';
                }

                compiletime killthread;

                print: "STOP THREAD";

                for .j in |0|10|1| {;
                    print: .j + '0';
                }
            """,
            output="A0A1A2A3A4A5A6A7A8A9AASTOP THREAD0123456789"
        ),
        Test(
            "compiletime start and stop some thread",
            "".join("""
                thread nostack {;
                    while True{;
                        print: "A";
                    }
                }

                for .i in |0|10|1| {;
                    print: .i + '0';
                }

                compiletime killthread;

                print: "STOP THREAD";

                for .j in |0|10|1| {;
                    print: .j + '0';
                }
            """.replace(".j", f".j{i}").replace(".i", f".i{i}") for i in range(10)),
            output="A0A1A2A3A4A5A6A7A8A9AASTOP THREAD0123456789" * 10
        ),
        # checkversion
        Test(
            "Compiletime checkversion v0.0.0",
            code="""
                compiletime checkversion 0.0.0;
                print: "OK";
            """,
            output="OK"
        ),
        Test(
            "Compiletime checkversion current",
            code=f"""
                compiletime checkversion {SMART_VERSION[1:]};
                print: "OK";
            """,
            output="OK"
        ),
        # ---- error ----
        Test(
            "Expected keyword after compiletime",
            code="""
                compiletime;
                print: "ERROR";
            """,
            sucess=False
        ),
        # define
        Test(
            "Define syntax error 1",
            code="""
                compiletime define to 'A';
            """,
            sucess=False
        ),
        Test(
            "Define syntax error 2",
            code="""
                compiletime define VALUE 'A';
            """,
            sucess=False
        ),
        Test(
            "Define syntax error 3",
            code="""
                compiletime define VALUE to;
            """,
            sucess=False
        ),
        # debug
        Test(
            "compiletime debug error 1",
            code="""
                compiletime debug;
                print: "ERROR";
            """,
            sucess=False
        ),
        Test(
            "compiletime debug error 2",
            code="""
                compiletime debug a;
                print: "ERROR";
            """,
            sucess=False
        ),
        # realloc
        Test(
            "compiletime realloc error 1",
            code="""
                compiletime realloc;
                print: "ERROR";
            """,
            sucess=False
        ),
        Test(
            "compiletime realloc error 2",
            code="""
                .a = 'A';
                compiletime realloc .a;
                print: "ERROR";
            """,
            sucess=False
        ),
        Test(
            "compiletime realloc error 3",
            code="""
                .a = 'A';
                compiletime realloc .a to;
                print: "ERROR";
            """,
            sucess=False
        ),
        Test(
            "Compiletime realloc error var not defined",
            code="""
                compiletime realloc .a to .b;
                print: "ERROR";
            """,
            sucess=False
        ),
        Test(
            "Compiletime realloc error var exist",
            code="""
                .a = 'A';
                .b = 'B';
                compiletime realloc .a to .b;
                print: "ERROR";
            """,
            sucess=False
        ),
        Test(
            "Compiletime realloc error same variable",
            code="""
                .a = 'A';
                compiletime realloc .a to .a;
                print: "ERROR";
            """,
            sucess=False
        ),
        Test(
            "Compiletime invalid var name",
            code="""
                .a = 'A';
                compiletime realloc .a to b;
            """,
            sucess=False
        ),
        Test(
            "Compiletime realloc simple to advanced value error",
            code="""
                ~a = "STRING";
                compiletime realloc ~a to .b;
                print: "ERROR";

                .c = 'C';
                compiletime realloc .c to ~d;
                print: "ERROR2";
            """,
            sucess=False
        ),
        Test(
            "Unknow prefix for realloc",
            code="""
                .a = 'A';
                compiletime realloc .a to $b;
                print: "ERROR";
            """,
            sucess=False
        ),
        # log
        Test(
            "Compiletime log error missing string",
            code="""
                compiletime log ;
            """,
            sucess=False
        ),
        Test(
            "Compiletime log error bad value",
            code="""
                compiletime log error;
            """,
            sucess=False
        ),
        # kill thread
        Test(
            "Killthread but no thread running error",
            code="""
                print: "ERROR";
                compiletime killthread;
            """,
            sucess=False
        ),
        # checkversion
        Test(
            "Compiletime checkversion fail",
            code="""
                compiletime checkversion 9999.9.9;
                print: "ERROR";
            """,
            auto_confirm=True,
            sucess=False
        ),
        Test(
            "Compiletime checkversion error 1",
            code="""
                compiletime checkversion;
                print: "ERROR";
            """,
            sucess=False
        ),
        Test(
            "Compiletime checkversion error 2",
            code="""
                compiletime checkversion a.b.c;
                print: "ERROR";
            """,
            sucess=False
        )
    )

    BUILT_IN = (
        Test(
            "asm_entry test",
            code="""
                asm_entry: "A9 41 20 EF FF";  // print 'A'
                asm_entry: "A9 42 20 EF FF";  // print 'B'

                print: "OK";
            """,
            output="ABOK"
        ),
        Test(
            "asm_entry replace - address",
            code="""
                print: "00000"; // change the address of the asm_entry
                asm_entry: "4C @adress+8| A9 41 20 EF FF "; // the 4C jump after the code for print A
                print: "OK";
            """,
            output="00000OK"
        ),
        Test(
            "asm_entry replace - var",
            code="""
                .a = '@';

                asm_entry: "AD @var_adress:.a| 20 EF FF"; // print the value of .a with the address.
                print: "OK";
            """,
            output="@OK"
        ),
        Test(
            "quit function test",
            code="""
                print: "OK";
                quit:;
                print: "ERROR";
            """,
            output="OK"
        ),
        Test(
            "wozm test",
            code="""
                print: "OK";
                wozm:;
                print: "ERROR";
            """,
            output="OK"
        ),
        Test(
            "restart test",
            code="""
                print: "OK";    // this code can't be run because infinite loop.
                restart:;
            """,
            compile_only=True,
            compile_output="0400: A9 4F 20 EF FF A9 4B 20 EF FF 4C 00 04 00 "
        ),
        Test(
            "Input without return",
            code="""
                input:;
                print: "OK";
            """,
            stdin_test="A",
            output="OK"
        ),
        # --- error ---
        Test(
            "Bad hex on asm_entry",
            code='asm_entry: "A9 41 20 EF FG";',
            sucess=False
        ),
        Test(
            "Bad arg on quit",
            code="quit: 'A';",
            sucess=False
        ),
        Test(
            "Bad arg on wozm",
            code="wozm: 'A';",
            sucess=False
        ),
        Test(
            "Bad arg on input",
            code=".a = input: 'A';",
            sucess=False,
            stdin_test="E", # security if the compilation don't fail
        ),
        Test(
            "Bad arg on restart",
            code="restart: 'A';",
            sucess=False
        ),
        Test(
            "Bad replace on asm_entry - variable name",
            code="""
                asm_entry: "AD @var_adress:.a| 20 EF FF"; // the variable .a is not defined
                print: "ERROR";
            """,
            sucess=False
        ),
        Test(
            "Bad number on asm_entry - address",
            code="""
                asm_entry: "AD @adress+error| 20 EF FF";
                print: "ERROR";
            """,
            sucess=False
        )
    )

    VARIABLE_TEST = (
        Test(
            "Simple variable test",
            code="""
                .x = 1;
                .y = 2;
                print: '0' + .x;
                print: '0' + .y;
            """,
            output="12"
        ),
        Test(
            "Advanced variable test",
            code="""
                ~string = "STRING";
                print: ~string;
                print: ~string[0];
            """,
            output="STRINGS"
        ),
        Test(
            f"{compiler_data_run.MAX_VARIABLE_CREATED - 1} variable created",
            code="".join([f".var_{i} = 0;" for i in range(compiler_data_run.MAX_VARIABLE_CREATED - 1)]),
            output=""
        ),
        # --- error ---
        Test(
            "Variable prefix error",
            code="""
                a = 1;
            """,
            sucess=False
        ),
        Test(
            "Error max variable created",
            code="".join([f".var_{i} = 0;" for i in range(compiler_data_run.MAX_VARIABLE_CREATED + 1)]),
            sucess=False
        ),
        Test(
            "Error max variable created with advanced variable",
            code="".join([f"~str_{i} = \"\";" for i in range(compiler_data_run.MAX_VARIABLE_CREATED // 21)]) + "".join(f".var_{i} = 0;" for i in range(compiler_data_run.MAX_VARIABLE_CREATED % 21 + 1)),
            sucess=False
        )
    )

    TRY_TEST = (   # the test for try/except bloc
        Test(
            "Simple try test",
            code="""
                try{;
                    print: "TRY BLOCK";
                    error 'E';
                    print: "ERROR";
                }
                except{;
                    print: "EXCEPT BLOCK";
                }
                print: "END";
            """,
            output="TRY BLOCKEXCEPT BLOCKEND"
        ),
        Test(
            "Try block without error",
            code="""
                try{;
                    print: "TRY BLOCK";
                }
                except{;
                    print: "EXCEPT BLOCK";
                }
            """,
            output="TRY BLOCK"
        ),
        Test(
            "Try catch index error - 1",
            code="""
                .index = 30;
                ~str = "AAA";
                try{;
                    print: ~str[.index];
                    print: "ERROR";
                }
                except{;
                    print: "EXCEPT BLOCK";
                }
                print: "END";
            """,
            output="EXCEPT BLOCKEND"
        ),
        Test(
            "Try catch index error - 2",
            code="""
                .index = 30;
                ~str = "AAA";
                try{;
                    ~str[.index] = 'A';
                    print: "ERROR";
                }
                except{;
                    print: "EXCEPT BLOCK";
                }
                print: "END";
            """,
            output="EXCEPT BLOCKEND"
        ),
        Test(
            "Try catch divition by 0",
            code="""
                .a = 0;
                try{;
                    print: "TRY BLOCK";
                    .a = 10 / .a;
                    print: "ERROR";
                }
                except{;
                    print: "EXCEPT BLOCK";
                }
                print: "END";
            """,
            output="TRY BLOCKEXCEPT BLOCKEND"
        ),
        Test(
            "Error on except block",
            code="""
                try{;
                    print: "TRY";
                    error 'E';
                }
                except{;
                    print: "EXCEPT";
                    error 'E';
                }
                print: "ERROR";
            """,
            output="TRYEXCEPTEE"
        ),
        Test(
            "Try except block on try except",
            code="""
                try{;
                    print: '1';
                    try{;
                        print: '2';
                        error 'E';
                        }
                    except{;
                        print: '3';
                        }
                    print: '4';
                    error 'E';
                    }

                except{;
                    print: '5';
                    }

                print: '6';
            """,
            output="123456"
        ),
        # --- error ---
        Test(
            "Try without block",
            code="""
                try;
                print: "ERROR";
            """,
            sucess=False
        ),
        Test(
            "Except without block",
            code="""
                try{;
                    print: "TRY";
                }
                except;
            """,
            sucess=False
        ),
        Test(
            "Try missing except",
            code="""
                try{;
                    print: "TRY";
                }
            """,
            sucess=False
        ),
        Test(
            "Except missing try",
            code="""
                except{;
                    print: "EXCEPT";
                }
            """,
            sucess=False
        )
    )
    ADVANCED_LENGTH_TEST = (
        # --- compiletime min or max test ---
        Test(
            "Compiletime min max length 1",
            code="""
                // by default, the advanced length is 21.
                compiletime advanced min 10;
                compiletime advanced min 20;

                compiletime advanced max 30;
                compiletime advanced max 22;

                print: "OK";
            """,
            output="OK"
        ),
        Test(
            "Compiletime min error",
            code="""
                // by default, the advanced length is 21.
                compiletime advanced min 22;

                print: "KO";
            """,
            output="KO",
            sucess=False
        ),
        Test(
            "Compiletime max error",
            code="""
                // by default, the advanced length is 21.
                compiletime advanced max 20;

                print: "KO";
            """,
            output="KO",
            sucess=False
        ),
        Test(
            "Compiletime max error with changed length",
            code="""
                compiletime advanced max 10;

                print: "KO";
            """,
            output="KO",
            advanced_value_len=11,
            sucess=False
        ),
        Test(
            "Compiletime min error with changed length",
            code="""
                compiletime advanced min 10;

                print: "KO";
            """,
            output="KO",
            advanced_value_len=9,
            sucess=False
        ),
        Test(
            "Compiletime advanced syntaxe error 1",
            code="""
                compiletime advanced;
                print: "KO";
            """,
            output="KO",
            sucess=False
        ),
        Test(
            "Compiletime advanced syntaxe error 2",
            code="""
                compiletime advanced min;
                print: "KO";
            """,
            output="KO",
            sucess=False
        ),
        Test(
            "Compiletime advanced syntaxe error 3",
            code="""
                compiletime advanced max;
                print: "KO";
            """,
            output="KO",
            sucess=False
        ),
        Test(
            "Compiletime advanced syntaxe error 4",
            code="""
                compiletime advanced min error;
                print: "KO";
            """,
            output="KO",
            sucess=False
        ),
        Test(
            "Compiletime advanced syntaxe error 5",
            code="""
                compiletime advanced max error;
                print: "KO";
            """,
            output="KO",
            sucess=False
        ),
        # --- test change advanced value ---
        Test(
            "Long advanced value length",
            code=f"""
                ~str = "{'A' * 100}";

                print: ~str;

                ~str[0] = 'B';
                ~str[99] = 'C';
                ~str[-2] = 'D';

                print: ~str;

                ~str = "{"0" * 100}";
                print: ~str;
            """,
            output=f"{'A' * 100}B{'A' * 97}DC{'0' * 100}",
            advanced_value_len=100
        ),
        Test(
            "Short advanced value length",
            code="""
                ~str = "AAA";

                print: ~str;
                ~str[0] = 'B';
                ~str[-1] = 'C';

                print: ~str;

                ~str = "000";
                print: ~str;
            """,
            output="AAABAC000",
            advanced_value_len=3
        ),
        Test(
            "Advanced value with len=1",
            code="""
                ~str = "A";
                print: ~str;
                ~str[0] = 'B';
                print: ~str;
                ~str[-1] = 'C';
                print: ~str;

                ~str = "0";
                print: ~str;
            """,
            output="ABC0",
            advanced_value_len=1
        ),
        # --- error ---
        Test(
            "Advanced value length too small - 1",
            code="""
                ~str = "ERROR";
                print: ~str;
            """,
            output="",
            advanced_value_len=2,
            sucess=False
        ),
        Test(
            "Advanced value length too small - 2",
            code=f"""
                ~str = "{'ERROR' * 100}";
                print: ~str;
            """,
            output="",
            advanced_value_len=100,
            sucess=False
        )
    )

    THREAD_TEST = (
        # --- no stack mode ---
        Test(
            "Simple thread",
            code="""
                thread nostack {;
                    print: "THREAD";
                    print: 'A';
                }
                print: "MAIN";
            """,
            output="THREADMAINA"
        ),
        Test(
            "Loop on thread",
            code="""
            thread nostack {;
                while True{;
                    print: '1';
                }
            }

            for .b in |0|255|1| {;
                print: '2';
            }
            """,
            output="12" * 255 + "11" # 12121212121...11
        ),
        # --- shared stack mode ---
        Test(
            "Simple thread with shared stack",
            code="""
                thread nostack {;
                    print: "THREAD";
                    print: 'A';
                }
                print: "MAIN";
            """,
            output="THREADMAINA"
        ),
        Test(
            "Call function on shared stack mode",
            code="""
                def f{;
                    print: 'A';
                }
                def g{;
                    print: 'B';
                }

                thread stack{;
                    for .i in |0|10|1| {;
                        f:;
                    }
                }
                for .k in |0|10|1| {;
                        g:;
                    }
            """,
            output="ABABABABABA"
        ),
        Test(
            "Call a function with long time",  # this test have probleme
            code="""
                def f{;
                    for .i in |0|10|1| {;
                        print: 'A';
                    }
                }
                def g{;
                    for .j in |0|10|1| {;
                        print: 'B';
                   }
                }

                thread stack{;
                    f:;
                }

                g:;
            """,
            output="A" * 10 + "B" * 10 # this test have probleme
        ),
        # --- error ---
        Test(
            "Too many thread",
            code="""
                thread nostack {;
                    print: "THREAD 1";
                }
                thread nostack {;
                    print: "THREAD 2";
                }
                print: "ERROR";
            """,
            sucess=False
        ),
        Test(
            "Call a function in a no shared stack",
            code="""
                def f{;
                    print: "FUNCTION";
                }

                thread nostack {;
                    f:;
                }
                print: "ERROR";
            """,
            sucess=False
        ),
        Test(
            "Syntax error on thread - 1",
            code="""
                thread;
                print: "ERROR";
            """,
            sucess=False
        ),
        Test(
            "Syntax error on thread - 2",
            code="""
                thread uknow_option{;
                    print: "ERROR";
                }
            """,
            sucess=False
        ),
        Test(
            "Syntax error on thread - 3",
            code="""
                thread {;
                    print: "ERROR";
                }
            """,
            sucess=False
        )
    )

    MOD_TEST = (
        Test(
            "Simple module test",
            code="""
                .modulo = 10 % 3;
                print: .modulo + '0';
            """,
            output="1"
        ),
        Test(
            "Modulo with variable test",
            code="""
                .a = 20;
                .b = 3;
                .modulo = .a % .b;
                print: .modulo + '0';
            """,
            output="2"
        ),
        # --- error ---
        Test(
            "Modulo by zero test",
            code="""
                .a = 0; // need a runtime value
                .modulo = 10 % .a;
                print: "ERROR";
            """,
            sucess=False
        ),
        Test(
            "Sintaxe error on modulo",
            code="""
                .modulo = 10 %;
                print: "ERROR";
            """,
            sucess=False
        )
    )

    SHEBANG_TEST = (
        Test(
            "Shebang test",
            code="""#!/usr/bin/smart_emulator
                print: "OK";
            """,
            output="OK"
        ),
        Test(
            "Empty shebang",
            code="""#!
                print: "OK";
            """,
            output="OK"
        ),
        # --- error ---
        Test(
            "Shebang no in first line - 1",
            code="""
                print: "ERROR";
#!/usr/bin/smart_emulator
            """,
            sucess=False
        ),
        Test(
            "Shebang no in first line - 2",
            code="""

#!/usr/bin/smart_emulator
                print: "ERROR";
            """,
            sucess=False
        )
    )

    PTR_FUNCTION = (
        Test(
            "Simple pointer on arg",
            code="""
                def f: *~arg {;
                    print: ~arg;
                    ~arg = "STRING2";
                }

                ~my_value = "STRING1";
                f: ~my_value;
                print: ~my_value;
            """,
            output="STRING1STRING2"
        ),
        Test(
            "Advanced pointer on arg",
            code="""
                def f: *.arg1, *.arg2, *~str1 {;
                    print: .arg1;
                    print: .arg2;
                    print: ~str1;

                    .arg1 = 'A';
                    .arg2 = 'B';
                    ~str1 = "STRING2";
                }

                .a = '1';
                .b = '2';
                ~my_str = "HELLO";
                f: .a, .b, ~my_str;

                print: .a;
                print: .b;
                print: ~my_str;
            """,
            output="12HELLOABSTRING2"
        ),
        Test(
            "Return function with ptr",
            code="""
                def f: *.x, *~str {;
                    print: .x;
                    print: ~str;

                    .x = 'A';
                    ~str = "NEW STRING";

                    return '@';
                }

                .a = '1';
                ~my_str = "HELLO";
                .c = f: .a, ~my_str;

                print: .a;
                print: ~my_str;
                print: .c;
            """,
            output="1HELLOANEW STRING@"
        ),
        Test(
            "Recurcive pointer - 1",
            code="""
                def f1: *.arg1{;
                    .arg1 = 'A';
                }
                def f2: *.arg2{;
                    f1: .arg2;
                }

                .a = 0;
                f2: .a;
                print: .a;
            """,
            output="A"
        ),
        Test(
            "Recurcive pointer - 2",
            code="""
                def f1: *~arg1{;
                    ~arg1 = "FUNCTION1";
                }
                def f2: *~arg2{;
                    f1: ~arg2;
                }

                ~string = "STRING";
                f2: ~string;
                print: ~string;
            """,
            output="FUNCTION1"
        ),
        # --- error ---
        Test(
            "Set on ptr a value imediate",
            code="""
                def f: *.x, *~str {
                    .x = 1;
                    ~str = "STRING";
                    print: "ERROR";
                }
                f: 0, "HELLO";
            """,
            sucess=False
        ),
        Test(
            "2 ptr argument with same name error",
            code="""
                def f: *.x {;
                    .x = 'A';
                }

                def g: *.x {;
                    f: .x;
                    print: "ERROR";
                }
                print: "ERROR";
            """,
            sucess=False
        )
    )


    GLOBAL_TESTS = (
        *SYNTAXE_ERROR_TEST,
        *TESTS,
        *MATH_TEST,
        *RUNTIME_ERROR_TEST,
        *MODULES_TEST,
        *BOOLEAN_TEST,
        *TEST_INT_HEX,
        *TEST_CHAR,
        *ADVANCED_VALUE_TEST,
        *REGISTER_TESTS,
        *GOTO_TEST,
        *IF_TEST,
        *WHILE_TEST,
        *ESCAPE_CHARACTER,
        *BUILT_IN,
        *FUNCTION_TEST,
        *TEST_LIB,
        *FOR_TEST,
        *COMPILETIME_TEST,
        *VARIABLE_TEST,
        *ERROR_VARIABLE_KEYWORD,
        *TEST_COMPARATOR,
        *TRY_TEST,
        *THREAD_TEST,
        *INCREMENT_DECREMENT,
        *MOD_TEST,
        *SHEBANG_TEST,
        *PTR_FUNCTION,
        *TEST_OPERATION_ON_INDEX,
        *OPTIMIZE_TEST,
        *ADVANCED_LENGTH_TEST,
        *TEST_DOCS
    )

    try:
        for test in GLOBAL_TESTS:
            if isinstance(test, ModuleTest):
                test.run_modules()
            else:
                test.run()
    except StopTest as st:
        print(f"{Colors.BG_YELLOW}{st}{Colors.RESET}")

    if all_ok:
        print(f"{TEST_OK}{Colors.BG_GREEN}All tests without error!{Colors.RESET}\n({len(GLOBAL_TESTS)} tests run).")
    else:
        print(
            f"{TEST_ERROR}{Colors.BG_RED}Some tests failed!{Colors.RESET}",
            f"{Colors.RED}Error: {error_counter}/{len(GLOBAL_TESTS)}{Colors.RESET}",
        )

    PERCENT_OK = (len(GLOBAL_TESTS) - error_counter) / len(GLOBAL_TESTS) * 100
    PERCENT_ERR = error_counter / len(GLOBAL_TESTS) * 100

    print(f"\n{Colors.RED}{round(PERCENT_ERR, 2)}%{Colors.RESET} | {Colors.GREEN}{round(PERCENT_OK, 2)}%{Colors.RESET}")

    if PERCENT_OK == 100:
        print(f"{Colors.BG_GREEN}{Colors.BOLD}!!! EXCELLENT !!!{Colors.RESET}")
    elif PERCENT_OK >= 99.5:
        print(f"{Colors.BG_GREEN}Nice :){Colors.RESET}")
    elif PERCENT_OK > 99:
        print(f"{Colors.BG_BLUE}Good !{Colors.RESET}")
    elif PERCENT_OK > 98:
        print(f"{Colors.BG_YELLOW}So so...{Colors.RESET}")
    elif PERCENT_OK > 96:
        print(f"{Colors.BG_YELLOW}Not good :|{Colors.RESET}")
    elif PERCENT_OK > 92:
        print(f"{Colors.BG_RED}Bad :({Colors.RESET}")
    elif PERCENT_OK > 80:
        print(f"{Colors.BG_RED}{Colors.BOLD}What is the problem ??? :({Colors.RESET}")
    else:
        print(f"{Colors.BG_RED}{Colors.BOLD}VERY BAD :( :( :({Colors.RESET}")


    if not all_ok:
        exit_error()

except KeyboardInterrupt:
    print(f"\n{Colors.BG_YELLOW}Test stopped by user\nKeyboard interrupt.{Colors.RESET}")

    exit_error()

except Exception as e:
    print(
        f"{Colors.BG_RED}An error occurred during test: {e}{Colors.RESET}",
        traceback.format_exc(),
        sep="\n"
    )

    exit_error()