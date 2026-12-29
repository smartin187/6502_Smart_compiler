# 6502 Smart Compiler

![Logo](./img/logo_smart_small.png)

Smart Compiler is a project that aims to make programming on a Smarty Kit (an Apple-1 replica) simpler.

This repository contains a compiler for Smart code (a language created for the Smarty Kit) and an interpreter for that language (if you want to test a program without a Smarty Kit).

> Smart is in development. Some bugs are to fix. Report issues on GitHub if you have problems. New features will be added soon...

## Download

Report to the [GitHub releases](https://github.com/smartin187/6502_Smart_compiler/releases) for get Smart, or clone the repository and use python 3.13 for run it.

> For install, read the description of the releases.

## The Smart programming language

Smart is a very simple programming language. If you need more features, you should use BASIC instead, or write assembly directly.

_New features will be added soon..._

The advantage of Smart is that it is optimized for the Smarty Kit (for the 6502).

Once your program is ready, you can either [compile it](#compile-smart-code) or [run it in the interpreter](#interpret-smart-code-emulator).

### Writing Smart code

Below is the complete list of Smart features and syntax.

#### Generic syntax

Smart instructions must be separated by semicolons `;`. Newlines and spaces can be added anywhere in your code.

##### Comments

Smart comments use two slashes: `//`. Everything that follows on the same line is ignored.

#### Value types

On Smart, they are 2 value types: simple and advanced.
- The simple value are saved on 1 byte, it can be and boolean, integer beetween 0 and 255, or a character.
- The advanced value are saved on some bytes, by default 21 bytes (can be changed, **but changer for all advanced values**). It can be used for string, list of simple value, or long int number (signed).

> The 2 value types have different representation:
> - For the simple value, they are boolean, integer, character
> - For the advanced value, they are string, list of simple value, long int number (signed).

> **But it is the same value type**. You can set on a variable for simple value `'A'` and next `1`, or you can do `'A' + 1 + True`.

##### Simple value (on 1 byte):

###### `bool` value

Can be `True` or `False` (upper case in first character).

###### `hex` value

This value is a 1-byte hexadecimal number, ranging from `00` to `FF`.

**You need to set `0x` before:**
- `0x00`
- `0x41`

If work as `int` value.

###### `int` value

This value is between 0 and 255.

###### `char` value

This value is a 1-byte character. Here is the list of allowed characters:

`!"#$%'()*,+-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\]^_`

The character must be wrapped in single quotes.

Examples:
- `'A'`
- `'B'`
- `'1'`

---

##### Advanced value (on some bytes):

This value is saved by default on 21 bytes, so the max length of an advanced value is 21 characters if you don't [change the default value](#change-the-size-of-advanced-value).

###### `str` value

It starts and ends with double quotes.

Allowed characters are the same as for [`char`](#char-value).

> **Only on print function**, the `str` can be longer than the size of advanced value **if the string is know at the compile time!**. For other `str`, the max length is 21 by default.

**Escape characters**

One `str`, you have escape characters.

- `\r`: carriage return
- `\"`: for have a `"`

###### F-string

F-string is a mode for add simple value inside a `str` value.

F-string start with `F` and have `{}` for add a simple value.

`F"TEXT{SIMPLE_VALUE}TEXT"`

###### `list` value

`list` value is an other representation of advanced value value.

`list` start with `[` and end with `]`. Inside, you can add simple value separated by `,`.

```
[SIMPLE_VALUE,SIMPLE_VALUE] // you can set by default 21 element (simple value) in advanced value.
```

**Index on advanced value:**

See the documentation of [advanced variable](#indexing-on-advanced-variable-list-or-str) for indexing on advanced value (`list` or `str`).

###### `long int` value

The long int value is an integer, signed.

**Syntax:** the long int signed start with `l`, next the number. The number can be negative.
```Smart
l1;
l-5;
l999999999;
```

> The operator for long int are not the same as simple value operator. See [operator](#operator) for more information.

**The value can be beetween:**
- By default, with 21 for advanced value:

  Minimum: `-(2^(21 * 8 - 1)) = -187072209578355573530071658587684226515959365500928`
  Maximum: `2^(21 * 8 - 1) - 1 = 187072209578355573530071658587684226515959365500927`

- If you change the size of advanced value, the minimum and maximum change. `L` is the length of advanced value in bytes:

  Minimum: `-(2^(L * 8 - 1))`
  Maximum: `2^(L * 8 - 1) - 1`

**Exemple:**
```Smart
~my_long_int = l98794612316549;
if ~my_long_int == l98794612316549 {;
    print: "THE LONG INT IS GOOD!";
}
```

##### Change the size of advanced value

You can change the size of advanced value at compile time. All advanced value take the same size (you can't do on the same programme 2 advanced value with different size). For change the size of advanced value, use the flag `--advanced-len=...`. The maximum size is 255. The default size is 21.

```bash
# If you download the packaged version:
smart_compiler --advanced-len=10 program.sma

# If you use the source code:
python3 main.py --advanced-len=10 program.sma
```

> For the flag, see [the flags](#the-flags).

> The size of advanced value can be 1, but it is not helpful. But it can't be 0.

> If the size of advanced value is very hight, you can have problems of memory...

###### Performance

If you reduce the size of advanced value, the programme began smaller and faster, and it took less memory. So set the minimum size of advanced value for your program.

#### Using registers

In Smart, you can directly modify the value of an accumulator register.

However, it is not recommended, because registers are used for many operations (your value may get overwritten...)

The three available accumulators are A, X, and Y.

To assign a value, use the syntax `RegisterName = Value`:
```Smart
A = 0x00;  // put the hex value into A
A = 'B'; // put the character B into A
```

Registers X and Y are rarely used directly, because they are normally used for loops...

#### compiletime keyword

The `compiletime` keyword is used to set a action during compilation.

##### `compiletime define`

The `compiletime define` keyword is used to define a constant, or code at compile time. The value can't be changed at runtime.

```Smart
compiletime define MY_CONSTANT to 'A';

print: MY_CONSTANT;

compiletime define MY_CODE to print: "HELLO";

MY_CODE;
```

> The define replace the name to the value. But the replace is not set on a line with `compiletime`...

###### Redefine

You can redefine a define, but you will have a warning...

```Smart
compiletime define MY_CONSTANT to 'A';
print: MY_CONSTANT; // A
compiletime define MY_CONSTANT to 'B'; // Warning: redefine MY_CONSTANT
print: MY_CONSTANT; // B
```

> But the define can't be changed at runtime.

##### `compiletime debug`

If you have problem with your code, you can use `compiletime debug` for print the line running at the run time.

For activate the debug, set:

```Smart
compiletime debug True;
// or
compiletime debug 1;
```

For remove the debug, set:

```Smart
compiletime debug False;
// or
compiletime debug 0;
```

> **Warning**: the debug value (True, False, 1 or 0) can't be a runtime value (variable, return-function...).

When debug is activated, for all lines running, the line is printed before the line is run.

> On SmartyKit or Apple 1, some character are not allowed. On the line printed, if a letter is lowercase, the letter will be printed as uppercase. If the character can't be printed, the character is replaced by `?`.

**Example:**
```Smart
compiletime debug True;
.a = 1;
.b = 2;
.é = 3; // the character 'é' can't be print
print: 'A';
```

The output will be:

```
.A = 1
.B = 2
.? = 3
PRINT: 'A'
A
```

> Note: the comment and the `;` are removed.

**Careful**: the hex generated with debug activated can be big! If you can, use debug only for some lines and next set `compiletime debug False;`. Moreover, the program will be slower...

If you use the [Smart Emulator](#interpret-smart-code-emulator), you can set the speed to maximum. See [Speeding up program execution](#speeding-up-program-execution).

##### `compiletime realloc`

The `compiletime realloc` is used for realloc a old variable to a new variable.

You can use when a variable is used in a time, but not used after. So you can realloc the variable to a new variable for save memory.

See [Variables](#variables) for more information about variable.

Syntax:
```Smart
.old_variable = value;
compiletime realloc .old_variable to .new_variable;
```

For example:
```Smart
.a = 1;
compiletime realloc .a to .b;
.b = 'A';
print: .b;
```

> Note: the address of new variable is the same to old variable. So if you don't change the value of new variable, the value of old variable is used.

Example:
```Smart
.a = 'A';
compiletime realloc .a to .b;
print: .b; // A
```

> You can't realloc a variable of a different type: simple value and advanced value.

For example, you can't do:
```Smart
.simple_value = 1;
compiletime realloc .simple_value to ~advanced_value; // ERROR

~advanced_value = "HELLO";
compiletime realloc ~advanced_value to .simple_value; // ERROR
```

##### `compiletime log`

You can set a message on the log of compiler.

For example it is helpful if you make a library and you want to give information:

```Smart
// your library
def function{;
    // code of function
}

.constent = 1;

compiletime log "Library was successfully compiled!";
```

On the output of compiler, you will have:
```log
SmartCompiler INFO: [Compiletime info]: Library was successfully compiled!
```

##### `compiletime checkversion`

This command check if the version of compiler is good for compile the code:

```Smart
compiletime checkversion 0.0.0;
```

If the version of compiler is smaller than the version test, the compiler show a error message and the user can choose to continue or not the compilation (`y/n` question).

If the version is compatible, the compiler show a log info message for confirm the version is compatible.

> It can be helpful on library: you can control if the minimum version for your library is good for compile the code.

##### `compiletime advanced min` and `compiletime advanced max`

You can set a minimum and maximum size for advanced value (see [change the size of advanced value](#change-the-size-of-advanced-value)). It is helpful if you make a library or a programme and you need a minimum size for advanced value.

You can set the minimum size and or the maximum size. If the size is not good, it will make an error during the compilation.

```Smart
// The default length is 21

compiletime advanced min 10; // It is good
compiletime advanced max 30; // It is good
// Error:
compiletime advanced min 30; // Error
compiletime advanced max 15; // Error
```

#### Variables

On Smart, they are 2 variables type: simple and advanced.

Simple variable can be used for simple value ([`bool` value](#bool-value), [`hex` value](#hex-value), [`int` value](#int-value), and [`char` value](#char-value)).

Advanced variable can be used for advanced value ([`str` value](#str-value), [`list` value](#list-value), and [`long int` value](#long-int-value)).

> **Careful**: advanced value need a lot of memory!

##### Simple variable

Simple variables must start with a dot `.`.


###### Syntax

The syntax is `.variable_name = value;`.

Variable names can contain lowercase letters, digits, and underscores `_`. A leading dot `.` is required, but dots cannot appear elsewhere in the name.

To use the value of a variable (for example, in a function), write the variable name (including the leading dot).

##### Advanced variable

The syntax is `~variable_name = "VALUE";`.

Variable names can contain lowercase letters, digits, and underscores `_`. A leading tilde `~` is required, but dots cannot appear elsewhere in the name.

To use the value of a variable (for example, in a function), write the variable name (including the leading tilde).

>Careful: advanced variable cannot be used for some operation (like math operation...).

###### Indexing on advanced variable (`list` or `str`)

For get a value from an index on advanced variable (`list` or `str`), use: `~var[index]`.

Index need to be a value between `0` and `20`, or `-21` and `-1` (for reverse index) if you don't change the default value. Else the maximum index is the length of advanced value - 1.

You can set a variable for the index, but the index can't be negative. If you need a negative index, you can do: `~var[21-.my_variable]` (or other value if you change the default length).

You can also change value of an index on advanced variable:
```Smart
~var[index] = 'A';
```

> **Carful**: on Smart, advanced value can be used for string (`str`), `list`, but also for long int number. If an advanced variable have a long int number, you can change the value of an index, **so you edit the number**.
> For exemple, for the long int `l16549`, the advanced value is `[0x00 ... 0x00, 0x40, 0xA5]` as `list` value. So if you do `~var[-1] = 0xA6`, the long int number is changed to `l16550`.
> **Please** don't change the value of an index for the long int number.
> Only, you can do `.x = ~long_int[-1]` if you like to convert the long int value to a simple value **AND** to the long int value is smaller than 256 (else the simple value will be a truncated version of the long int).

#### Increment and decrement variable

You can set `++` or `--` after a variable for increment or decrement the variable.

```Smart
.my_variable = 1;
.my_variable++; // increment .my_variable to 2
.my_variable--; // decrement .my_variable to 1
```

You can increment or decrement on a simple variable or on an index of advanced variable.

> **Actually, the runtime value for index for increment or decrement is not implemented...**

```Smart
~str = "AAA";
~str[0]++; // increment the first char of ~str to 'B'
print: ~str; // print "BAA"
```

But you can't set a runtime value for index for increment/decrement:
```Smart
.x = 0;
~str = "AAA";
~str[.x]++; // error
```

#### Labels (anchors)

You can create labels (anchors) and later use the [`goto`](#goto) function to jump to a label.

##### Syntax

The syntax is: `#label_name;`.

You can then use [`goto`](#goto).

#### Operator

Operator are the mathematical operator and logic operator.

They are operator for simple value or for advanced value. Only `==` exist for simple and advanced value, but you can't compare a simple value with an advanced value.

##### Operator for simple value

###### Addition `+`

Add tow value.

> Note: if the result exceeds 255, the carry flag is set to 1.

###### Substraction `-`

Substract tow values.

###### Multiplication `*`

Multiply tow values

###### Division `/`

Division integer of 2 values. The result is round for a integer result.

Set a [runtime error](#runtime-error) if division by 0.

###### modulo `%`

Return the modulo of 2 values.

Set a [runtime error](#runtime-error) if modulo by 0.

##### Operator for advanced value

**Careful**: some operator for advanced value are not totally native for Smart. For the long int operator, you need to import a library for this operator:
```Smart
import "advanced_number/long_int.sma";
```

###### Long int addition `l+`

Add 2 long int value. You need to import the long int library first.

> If the result exceed the max of min value of long int, the long int value return to the min or max value:

```Smart
import "advanced_number/long_int.sma";
~result = l20000 l+ l1000;
if ~result == l21000{;
    print: "THE RESULT IS GOOD!";
}
```

###### Long int subtraction `l_`

Subtract 2 long int value. You need to import the long int library first.

> If the result exceed the max of min value of long int, the long int value return to the min or max value:

```Smart
import "advanced_number/long_int.sma";
~result = l20000 l_ l1000;
if ~result == l19000{;
    print: "THE RESULT IS GOOD!";
}
```

> Note: the operator is `l_` and not `l-`.

##### Operator for advanced value or simple value

###### equality `==`

Compare 2 value, return True if value are equal False else.

> This value can be an advanced value. If it is the case, the advanced value can't be compared to an other value type.

####### Example

```Smart
.a = "ABC" == "ABC";

.b = l1649 == l1649;

.c = 10 == 10;

.d = 'A' == 65;
```

#### Condition

You can use a conditional block with `if`.

```Smart
if condition{;
    // code
}
```

The condition is a value (int, char, boolean value...). If the value is not `0`, the block is run.

Then an `if` block, you can set a `elif` block. This condition is verified if the condition of `if` block is `False`.

```Smart
if False{;
    print: "IF CODE";
}
elif True{;
    print: "ELIF CODE";
}
```

>You can have several `elif` block.

Then an `if` or `elif` block, you can set a `else` block:

```Smart
if False{;
    print: "IF CODE";
}
else{;
    print: "ELSE CODE";
}
```

##### Example

```Smart
if True == True{;
    print: "THE CONDITION IS TRUE";
}
```

#### Loop

You can do loop in Smart.

Smart have the [`while` loop](#while-loop).

>Moreover, you can build your own loop with [goto](#goto) and [label](#labels-anchors).

>Note: you can also set a infinit loop with recursive function. It work, the perf are low...

On loop, you can use [`break`](#break) and [`continue`](#continue) keyword.

##### `while` loop

This loop is runing as long as the condition is `True`.

If you set `True` on the condition, you have an infinity loop.

###### Syntax

```Smart
while True{;
    print: "INFINIT LOOP";
}
// you can set any condition:
.my_variable = 1;
while 1 == .my_variable{;
    // ...
}
```

On `while` loop, you can use [`break`](#break) and [`continue`](#continue) keyword.

##### `for` loop

The for loop repeats a block of code from a start value to an end value with a step, or iterate on an advanced value.

> It the loop iterate on advanced value, the loop repeats the size of advanced value times (the default length of advanced value is 21).

You can get the current value of the loop, or not use the current value of the loop.

**Repeat from start / end:**
```Smart
// if you need the current value of the loop:
for .variable in |start|end|step|{;
    // code
}
// if you don't need the current value of the loop (most speed):
for _ in |start|end|step|{;
    // code
}
```

You can also set a variable or expression for start, end, and step.

```Smart
.a = 0;
.b = 10;
.c = 1;

for .i in |.a + 1|.b * 2|.c|{;
    print: 'A';
}
```

**Iterate on advanced value:**
```Smart
~string = "ABCDEFG";
for .char in ~string {;
    print: .char;
}
```

###### If start is more than end

If the start value is more than the end value, **the loop is run!**.

The counter is incremented by step value, and when the counter is more than 255, the counter is set to 0. Finally, the counter is incremented, and when the counter is **equal** to end value, the loop is stop.

For example:

```Smart
for .i in |10|5|1|{;
    print: 'A';
}
```

The counter start to 10, is incremented to 255 and then to 0, and after is to 5.

###### If the counter is never equal to end value

**Careful**: if the counter is never equal to end value, the loop is infinite!

```Smart
for .i in |0|5|2|{;
    print: 'A';
}
```

This loop have not end!

**Examples:**
```Smart
// for loop with current value of the loop:
for .i in |0|10|1|{;
    print: '0' + .i;
}
// for loop without current value of the loop:
for _ in |0|10|1|{;
    print: 'A';
}
```

On `for` loop, you can use [`break`](#break) and [`continue`](#continue) keyword.

##### `break`

Use this keyword for go out of loop.

###### Syntax

```Smart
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
```

##### `continue`

Use this keyword for restart the loop.

###### Syntax

```Smart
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
```

#### Functions

Smart provides several built-in functions. You can build your own function.

The call syntax is: `functionname: argument;`.

Some functions do not take any arguments, but you still need to include the colon `:`.

They are return-function and function. If the function is a return-function, you can do:
```Smart
.variable = function_name:;
```

##### Smart built-in functions

###### `print`

This function prints a character to the screen.

The value can be a `char`. It can also be a `int` (in which case the ASCII code is used), and you can also use an advanced value (`str` recommended). If you print an advanced value, it prints all byte of advanced value as ASCII code, so if the advanced value is a `str`, it prints the characters.

**Example**

```Smart
print: 0x41;  // using hex, 0x41=65 (ASCII code for A)
print: '1'; // using a char
print: "HELLO WORLD";   // using a str

.my_variable = 0x42;
print: .my_variable; // B
print: 0x42 + 1;  // C
```

###### `input`

This function is a return-function. This function return a char value of pressed key.

Example:
```Smart
.key = input:;

print: .key
```

###### `goto`

This function jumps to a [label](#labels-anchors).

First define a label, then use this function to jump back to it.

Pass the label name as the argument.

This feature is mainly used to create loops.

**Example**

```Smart
#loop;

print: "INFINITE_LOOP!";

goto: loop;
```

###### `asm_entry`

Use this function for enter assembly code for MOS 6502.

**Warning:** if you use the [Smart Emulator](#interpret-smart-code-emulator), `asm_entry` can cause errors...

Example:
```Smart
asm_entry: "A9 41 20 EF FF";    // display A on monitor
```

**Replace on `asm_entry`:**

You can set special sequence on `asm_entry` for get the current address or the address of a variable.

_Current address:_

Set on the `asm_entry` the sequence `@adress` for get **the address of first byte of hex code**.

```Smart
print: "AAA";   // this code change the current adress

asm_entry: "A9 41 20 EF FF 4C @adress"; // make a infinite loop with print 'A'
```

With `@adress` sequence, you can set a offset on the address with `+` or `-`. The sequence is `@adress+offset|` or `@adress-offset|`:

```Smart
asm_entry: "A9 41 20 EF FF 4C @adress+2|"; // make a infinite loop with print 'A' without LDA on the loop.
```

> Don't forget the `|` after the offset!


_Address of variable:_

You can get the address of a variable with `@var_adress`. The sequence is `@var_adress:.var|` or `@var_adress:~advanced_var|`.

```Smart
.a = 'A';

asm_entry: "AD @var_adress:.a| 20 EF FF ";  // print .a

~b = "HELLO";
asm_entry: "AD @var_adress:~b| 20 EF FF ";  // print the first char of ~b

```

###### `wozm` (Woz Monitor)

This function stop program and return to Woz Monitor.

This function go to `FF1F`, the Woz Monitor `GETLINE`.

Not take any argument.

###### `quit`

This function exits the program.

It does not take any arguments.

> `quit` stop the program but not return to Woz Monitor. Use `wozm` if you want to return to Woz Monitor.

###### `restart`

This function restart the program (the program go to the first operation).

##### Build your own function

You can build your own function.

The syntax is:
```Smart
def name_of_function{;
    // function code
}
```

For use your function:
```Smart
name_of_function:;
```

If your function have parameters:
```Smart
def f: .arg1, .arg2{;
    // code of function
}

// call of function:
f: 1, 2;
```

A parameter of a function can also be a advanced value:

```
def f: ~arg1, ~arg2{;
    // code of function
}
// call of function:
f: "STR1", "STR2";
```

> Careful: with recursive function, the parameter of the function are shared with all call of the function.

On function with parameters, you can set the edit variable mode: at the end of the function run, the value of the parameter is set to the variable given in the call of function. Set `*` before the name of parameter on function:

```Smart
def f: *.arg1, *.arg2{;
    .arg1 = 'A';
    .arg2 = 'B';
}

.a = 0;
.b = 0;
f: .a, .b;

print: .a;
print: .b;
```

> Note: the value given must be a variable, not a direct value.

If your function is a return-function, you need the line:
```Smart
def returnfonction{;
    // code of function
    return 1;
}
```

> **Careful**: some bug are to fix with return function!

You can do a recursive function. Smart use the stack for the recursive function. You can have a max recursive of 128 (`256/2`).

> If you exceed the max recursive of 128, you will have stack overflow and the program can crash.

#### import modules

Smart can import a module. When you import it, you get the function and variable of module.

Use `import` keyword for import a module.

```Smart
import "module_name.sma";
```

The file "module_name.sma" is searched in 3 paths:
- The relative path were the compiler is run (the current path)
- The path of global library: on Linux: `/usr/lib/Smart-SmartyKit/global_lib/`, on Windows: `C:\users\you\AppData\Local\Smart-SmartyKit\lib\global_lib\`
- The path of Smart library: on Linux: `/usr/lib/Smart-SmartyKit/smart_lib/`, on Windows: `C:\users\you\AppData\Local\Smart-SmartyKit\lib\smart_lib\`

You can search a module only on a path, use the keyword `from`:
```Smart
import "module_name.sma" from "lib"; // the global library
import "module_name.sma" from "smart"; // the Smart library
import "module_name.sma" from "file"; // search only on the current path
```

##### Standard modules

Smart have some standard modules.

On the GitHub repository, the modules are in `./smart_lib/`. See the [`readme.md` for library](./smart_lib/readme.md).

For use this library, please copy it to the path for Smart library and global library.


If you like to add a standard module for Smart, you can set a pull request. See the [add your library to project](#add-your-library-to-project) for more information.



#### Runtime error

You can set a runtime error with keyword `error`. The value after `error` is the error code (can be `char`, `hex`, `int`).

```Smart
error 'A'; // the error code is 'A'
```

If an runtime error is set, the program displays `E` and next the error code.

>**The error code is displayed as ASCII code.** If your error code is `65` the error code is `A`.

>Warning: if the ASCII code can't be display by SmartyKit, the runtime error print only `E`.

>Note: the value of `error` keyword can be a `bool`, but the character of `0` and `1` ASCII are not visible...

The program is stopped when a runtime error is set.

>If you use runtime error, you can say what is your error code. For example: error `A` is "invalid value", error `B` is ...

##### Runtime error built-in

They are built-in runtime error for some operation:
- error `'/'`: division or `%` (modulo) by zero
- error `'I'`: index out of range (for advanced variables)

_Please do not use this error code for your runtime error: you can't know what error is it..._

##### `try` `except` block

You can catch a runtime error with a `try` `except` block. When a error occurred on `try`, the program go to the `except` block.

```Smart
try{;
    // code
}
except{;
    // code
}
```

For example:
```Smart
try{;
    print: "TRY BLOCK";
    error '1';
    print: "THIS CODE WILL NOT RUN";
}
except{;
    print: "EXCEPT BLOCK";
}
```

> Warning: if you call a function for `try` block, and this function have a runtime error, the program don't go to the `except` block...

#### Multi-threading

> Careful: this functionality is in development. Some bug will be fix...

You can have multi-threading with Smart.

You can have only the main thread and a second thread.

They have 2 type of thread: thread with shared stack and thread without stack.

**Without stack:**

The mose simple is the thread without stack. On this case, only the main thread can call a function. The second thread can't call a function.

**With shared stack:**

This mode is more complex, and some bug are to fix. The stack is shared between the 2 thread. When a thread call a function, the other thread is frozen while the function is running. When the function is finished, the other thread restart.

> Do not use a function with a long time of execution on shared stack, because the other thread is frozen...

Syntax:

_No stack mode_
```Smart
thread nostack {;
    // code of second thread
}

// main thread
```

When the thread is declared, it start.

For example:

```Smart
thread nostack {;
    while True{;
        print: "WAITING...\r";
    }
}
for .i in |0|10|1|{;
    print: .i + '0';
}
```

_Shared stack mode_
```Smart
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
```

With shared stack, the second thread can call a function. **But when a thread call a function, the other thread are frozen.** When the function is finished, the other thread restart.

So you can use the shared stack mode, but use fast time function...


##### Performance

The performances of the multi-threading are not good on MOS6502. A lot of processor time is used for switch threads.

Moreover, the binary code can be very big.

> Use multi-threading only if you need it.

###### Processor time (approximate)

**No multi-threading**:
- 100% of processor (1MHz) for main thread

**Multi-threading**:

> For manage thread, need `16` time for all Smart operation (line of code and call function).

> A Smart operation: very variable, on average `8` time. Can be more if the operation have string.

_Approximate processor time:_
- ~ 70% (0,7MHz) for manage thread
- ~ 15% (0,15MHz) for main thread
- ~ 15% (0,15MHz) for second thread

#### Optimize code

They are a optimize mode for the compiler. You can activate it with the flag `--optimize`:
```bash
# If you download the packaged version:
smart_compiler your_file.sma --optimize

# If you use the source code:
python3 main.py your_file.sma --optimize
```

> For the flag, see [the flags](#the-flags).

The optimize mode can reduce the size of binary and the execution time. The optimize mode compute expression at compile time if it is possible.

For exemple:
```Smart
.x = 1 + 1; // on optimize mode, the binary will have 2 instead of 1 + 1.
.y = 1 + .x; // this expression will be not optimized by the optimize mode.
```


## Compile Smart code

Once you have your code, the first option is to compile it so it can run on a Smarty Kit (code is theoretically compatible with an Apple 1).

To do so, download this repository and run:

```bash
# If you download the packaged version:
smart_compiler your_file.sma

# If you use the source code:
python3 main.py your_file.sma
```

_Smart code typically uses the `*.sma` extension._

The compilation result is printed in the terminal, and it is also written to a file with the `*.asm` extension. In this example, the generated file is `your_file.asm`.

To use this code on the Smarty Kit, you can copy/paste it into the Woz Monitor (type `0400:` first if you set the entry point ad `0x0400`; otherwise, use the adress you set on the entry point).

To run the program, type `0400R` in the Woz Monitor (assuming `0400` is the program address).

If your program is long, you can also use the [Smart interpreter](#interpret-smart-code-emulator) on your computer so you don't have to copy it by hand. The interpreter is also useful for debugging, or when your program is slow to execute.

### The flags

On the command line, you have option for compilation (and also option for the emulator).

#### The flags of compiler

```bash
smart_compiler your_programme.sma      # If you download the packaged version
python3 main.py your_programme.sma     # If you use the source code
    --bin                  # Get a binary file (default is hex file)
    --regroup=number       # Regroup bytes in the output file (for hex file) Set -1 for no regroup.
    --show-lib-path        # Show the library path
    --version              # Get version of Smart
    --help                 # Get help of Smart Compiler
    --show-licence         # Get the licence of Smart
    --optimize             # Optimize the binary (find expression who can be computed at compiletime)
    --advanced-len=number  # Change the length of advanced value (default is 21)
    --entry-point=0xhex    # Set the entry point (on hexadecimal) of the programme (default is 0x400)
    --verbose              # Show all log, else print only WARNING ERROR and CRITICAL log
    --show-update          # Check for updates (show the newest version if it is not your current version)
```

#### The flags of emulator

```bash
smart_emulator your_program.sma           # If you download the packaged version
python smart_emulator.py your_program.sma # If you use the source code
    --hex-entry    # Run hex programme, you will write your hex on the entry
    --debug        # Run programme on debug mode
    --console      # Run the emulator on console (no GUI)
    --version      # Get version of Smart
    --help         # Get help of Smart Emulator
    --show-licence # Get the licence of Smart
    --print-all    # Show all character printable and the 0 to 9 unprintable character as ⁰¹²³⁴⁵⁶⁷⁸⁹. Default is to show only the printable character of Apple 1
```

> Note: with the emulator, you can also run only `smart_emulator` or `python smart_emulator.py` without any arguments for open the GUI (next you can open a Smart file with the GUI).

## Interpret Smart code (emulator)

If your program is long to type in, or if you don't have a Smarty Kit, you can use the Smart interpreter.

Note that another option is to use a real Apple-1 emulator to get the exact same behavior.

The Smart interpreter lets you execute Smart code directly on your computer.

Download the code, then run in a terminal:

```bash
# If you download the packaged version:
smart_emulator your_program.sma

# If you use the source code:
python3 smart_emulator.py your_program.sma
```

A window opens with the interpreter. Your code will run as if it were on a Smarty Kit.

### Debugging with the interpreter

You can also use the interpreter to debug your program. It allows you to inspect RAM contents as well as the accumulator state and the carry flag.

In the interpreter window, click `see memory` to view memory in real time.

### Speeding up program execution

On a Smarty Kit, execution speed is slow. With the interpreter, you can increase the speed: click `setting`, then uncheck `run with speed of 1Mhz`. Execution will become much faster.


## Information about memory

Smart uses RAM.

- `0x0000` to `0x00FF`: Smart system:
  - `0x0000`: main thread pointer (byte 1) - used only in threading mode
  - `0x0001`: main thread pointer (byte 2) - used only in threading mode
  - `0x0002`: used for math operations (`*` and `/`)
  - `0x0003`: SaveAToIndex (index storage for advanced variables)
  - `0x0019`: second thread pointer (byte 1) - used only in threading mode
  - `0x001A`: second thread pointer (byte 2) - used only in threading mode
  - `0x001B`: SaveStr (string storage for advanced values)
  - `0x001B + advanced length`: SaveStrCMP starts after SaveStr; sized by the advanced value length.
- `0x100` to `0x200`: stack
- `0x0300` to `0x0400`: variables

## Contributors

**Contributors are welcome!**
You can contribute to the project by submitting a pull request on the GitHub repository with a fork.

By contributing, you can make or edit librarie, or edit the compiler or interpreter. If you like to make or edit librarie, see [add your library to project](#add-your-library-to-project) section.

You can also read the [to do](TODO.md) for see what you can do.

You can contact the [maintainer](#maintainer) for more information or for get help. Also ask what you can do on the project.

### Maintainer

> [all contributors](https://github.com/smartin187/6502_Smart_compiler/graphs/contributors)

- [smartin187](https://github.com/smartin187)

## Distribution of Smart

If you want to download Smart, see [download](#download).

For publish Smart, the Python script are compiled with Pyinstaller.

See [build releases](./build_releases/readme.md) for more information.

See also [licence](#licence) for distribut Smart.

## Add your library to project

Smart have some standard library. If you like, you can make a new library and do a pull request at the GitHub repository. See the [documentation for library](./smart_lib/readme.md) for more information.

## Licence

Copyright (c) 2026 smartin187

**Apache License, Version 2.0**

> See [LICENSE.md](./LICENSE.md)

## VS Code extension

An extension for VS Code set a coloration for Smart language.

Go to the repository: [smart_smartykit_vscode_extension-cpmpr](https://github.com/smartin187/smart_smartykit_vscode_extension-cpmpr).
