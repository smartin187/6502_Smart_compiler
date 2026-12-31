# Advanced number library

This library provides operations on advanced values representing signed long integers.

## Modules

### `long_int.sma`

This module provides functions for long integer addition, subtraction, and two's complement. It also enables the `l+` and `l_` operators.

#### Import this module

```Smart
import "advanced_number/long_int.sma";
```

When you import the module, you can use the operator `l+` and `l_` (substraction). You can also use manually the functions `add_long_int`, `sub_long_int`, and `twos_complement_long_int`.

#### Functions

The first parameters are the long integers to use. The last parameter is an advanced variable that receives the result.

- **`add_long_int: ~long_int_1, ~long_int_2, *~result_long_int`**
  Adds the two input values and stores the result in `~result_long_int`.

- **`sub_long_int: ~long_int_1, ~long_int_2, *~result_long_int`**
  Subtracts the second input value from the first and stores the result in `~result_long_int`.

- **`twos_complement_long_int: ~long_int, *~result_long_int_tow_complement`**
  Stores the two's complement of the input value in the result variable. This is equivalent to negating the long integer: `twos complement x -> -x`.

Initialize the result variable before calling a function:

```Smart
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
```

#### Operators

For use this operator, you need to import the module.

> The operator use the functions `add_long_int` and `sub_long_int` to do the operation.

- **`l+`**: adds two long integers.
- **`l_`**: subtracts two long integers. Use `l_`, not `l-`.

```Smart
import "advanced_number/long_int.sma";

~sum = l2000 l+ l1000;
if ~sum == l3000 {;
    print: "2000 + 1000 = 3000";
}

~difference = l2000 l_ l3000;
if ~difference == l-1000 {;
    print: "2000 - 3000 = -1000";
}
```

The operands can also be advanced variables:

```Smart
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
```

#### Notes

- Long integers can be compared with `==` when both values are long integers. A long integer cannot be compared with a simple value.
- With `N` bytes per advanced value, the signed range is `-(2^(N * 8 - 1))` to `2^(N * 8 - 1) - 1`.
