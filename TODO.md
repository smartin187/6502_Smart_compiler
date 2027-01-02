# To Do

The future features of Smart, or fix bugs.

If the task is a fix, the text is _italic_.

If the task is an important feature, the text is **bold**.

The task with `?` is a task that is not sure if it will be implemented.

If the task is a bug you can also add an issue on GitHub.

## Tasks

- _Fix: small bug on windows: the path of the library is not joined correctly: ...lib\global_lib\screen_tool/screen_tool.sma_
- Add operator: `^`... Add comparator: `AND` `OR` `>` `<=`
- Make the libraries for Smart: `math` ?
- **Add string and list with size variable ?**
- Add class object for Smart ?
- For Smart system variable, use 0 page mode
- Add for variable: `.x += ...`.
- Add on increment/decrement on advanced value the index on runtime value: `.x = 1;~str="";~str[.x]++;`
- Better threading: fix some problems with no shared stack + add some tests
- On thread, add swith when a print beetween all character + add a swith on the input (the loop of input)
- On math, add parentheses `(1+2)*3`
- On the library input, add new features:
    - set a readline with print character
    - add a clear string (clear the string when the end is `\r` for exemple) on end mode...
- On string library, add replace...
- Add new test with using timeout: while True test... And add option for when the time is out, the output is given and test if the output is correct.
- Set a refactor for build-in function: add all build-in at class SmartBuiltin, and maybe add a better control of argument. Maybe set a new module. And finally, refactore the class SmartBuiltin: this class is for a function, and on a module, set the instances of this class?
- Add new auto test: set some test with thread on modules
- Add test for lib:
    - Add test for assembly lib
    - Add test for dynamic_run **need a refactor on emulator for run this lib**
    - Add test for memory lib **need to have dynamic_run ok on emulator**
    - For the module `advanced_operation.sma` of assembly.
- For some library using `asm_entry`, use the assembly lib.
- For assemnbly lib (simple operation), set a module for get only the OP code on define and not the asm_entry function.
- Add new runtime error: for recursion error max. Use `Treansfert stack ptr to X` and `Compare X` for check if the stack will be overflowed. Set the runtime error `ER`.
- Add the documentation for flag on emulator and compiler. Use `--help`
- Add new flag:
    - Add a flag for change the lenght of advanced value (actually 21): `--advanced-len=...`
    - Add new optimize for the flag `--optimize`:
        - If `while True`, set infinit loop.
        - If `if True`, not compile `else` and `elif` bloc + remove the condition `True`.
        - If `if False`, not compile `if` bloc.
- On except bloc, add a variable for get the error code: `except to .error_code{;}`
- Add a ramdom lib:
    - Some function for ramdom:
        - A function with a pre defined value, set 256 ramdom value between 0 and 255 (all value need to be different). `ramdom_256` (need to fix the problème with function `address_counter`)
- Add the script for build to a pipeline on GitHub Actions
- Probleme with this code :
```Smart
import "string/string.sma";
~my_string = "ABCD";
.len = str_len: ~my_string;
print: .len + '0'; // 4
~my_string = "";
.len = str_len: ~my_string;
print: .len + '0'; // 0
```
-> It print `44` and not `40`

- refactor with try except: add to if a function is call on a try except bloc, if they are a runtime error on the function, use the except bloc (actuelly not work)
- need to fix probleme: if 2 name of function start with same name (`a` and `ab`), if a call of ab, the call is for a on the placeholder with replace. need to set on the placeholder a id instead of the name of function.