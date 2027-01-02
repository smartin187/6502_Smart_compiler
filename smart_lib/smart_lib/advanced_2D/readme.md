# Advanced 2D

This library is for make advanced values nested arrays. It is an advanced value of advanced value.

With this library, you can do:
- List of lists
- List of strings
- List of long int numbers
- And any other advanced values if you need to do a list of advanced values.

## Module `advanced_2D.sma`

Import this module for use this library.

### Configure compilation

**This library need a lot of memory!** The advanced value length need to be 22. Use `--advanced-len=22` for compile your program by default.

Next you need to set the size of advanced value inside the advanced 2D. You need to edit the file `advanced_2D.sma` for change `ADVANCED_INTERNAL_LEN` and `advanced min` (see the comments for instructions).

### Import the module

```Smart
import "advanced_2D/advanced_2D.sma";
```

### Use advanced 2D

First, you need to make an advanced value, empty if you want to all advanced value inside are empty. If the advanced value is not empty, some advanced value inside will have the value you put on the advanced value.

Next, you can use this 4 function:
- **`get_advanced_2d_base: ~advanced_2d, .advanced_2d_x, ~result`**

   Get on `~result` variable the advanced value at the position `.advanced_2d_x` of the advanced value 2D `~advanced_2d`.

- **`set_advanced_2d_base: ~advanced_2d, .advanced_2d_x, ~value_base`**

  Set on `~advanced_2d` the advanced value `~value_base` at the position `.advanced_2d_x`.

- **`get_advanced_2d: ~advanced_2d, .advanced_2d_x, .advanced_2d_y`**

  **This function return** the simple value at the position `.advanced_2d_x` and `.advanced_2d_y` of the advanced value 2D `~advanced_2d`. In other words, this function get the advanced value at the position `.advanced_2d_x`, and next get the simple value at the position `.advanced_2d_y` of the advanced value get before. It is as do `advanced_value[x][y]` in some programming language.

- **`set_advanced_2d: *~advanced_2d, .advanced_2d_x, .advanced_2d_y, .value`**

  Set the value `.value` at the position `.advanced_2d_x` and `.advanced_2d_y` of the advanced value 2D `~advanced_2d`. The `x` and `y` indices work as `get_advanced_2d`...

**Example:**

```Smart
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
```