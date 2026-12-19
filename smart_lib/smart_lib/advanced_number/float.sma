
// 1 01011110 11000000000000000000000
// signe exponent mantissa
// 10101111 01100000 00000000 00000000

def get_bits_from_simple: .simple_value, *~result_bits {;
    // get an advanced value of boolean with the bits of simple value (for exemple: 0b10101010 -> [true, false, true, false, true, false, true, false])
    .bits_counter = 0;

    while .simple_value != 0 {;
        .bit = .simple_value % 2;
        .simple_value = .simple_value / 2;
        ~result_bits[.bits_counter] = .bit; //== 1;
        .bits_counter++;
    }

}

// this byte variable can be used by some function...
~byte_0 = [];
~byte_1 = [];
~byte_2 = [];
~byte_exponent = [];

def get_exponent: ~float_exponent{;
    // the exponent with IEEE 754 on 32 bit are 8 bit, from 1 to 9
    ~byte_0 = [];
    ~byte_1 = [];


    get_bits_from_simple: ~float_exponent[0], ~byte_0;
    get_bits_from_simple: ~float_exponent[1], ~byte_1;

    .bits_counter = 1;
    while .bits_counter < 8 {;
        ~byte_exponent[.bits_counter-1] = ~byte_0[.bits_counter];
        .bits_counter++;
    }

    ~byte_exponent[7] = ~byte_1[0];

    .bits_counter = 0;
    .exponent = 0;
    while .bits_counter < 8 {;
        .exponent = .exponent * 2 + ~byte_exponent[.bits_counter];
        .bits_counter++;
    }

    return .exponent;
}

def get_mantissa: ~float_mantissa, *~result_mantissa {; // mettre le 1 caché ???
    // get the mantissa from a float
    ~byte_0 = [];
    ~byte_1 = [];
    ~byte_2 = [];

    // the mantissa with IEEE 754 32 bits are on 23, from 9 to 31

    get_bits_from_simple: ~float_mantissa[1], ~byte_0;
    get_bits_from_simple: ~float_mantissa[2], ~byte_1;
    get_bits_from_simple: ~float_mantissa[3], ~byte_2;

    // set the bit of first byte
    .bits_counter = 1;
    while .bits_counter < 8 {;
        ~result_mantissa[.bits_counter-1] = ~byte_0[.bits_counter];
        .bits_counter++;
    }

    // set the bit of second and third byte
    .bits_counter = 0;
    while .bits_counter < 8 {;
        ~result_mantissa[7 + .bits_counter] = ~byte_1[.bits_counter];
        ~result_mantissa[15 + .bits_counter] = ~byte_2[.bits_counter];
        .bits_counter++;
    }

}

def shift_right_mantissa: ~bool_float_mantissa, .shift_count, *~result_mantissa_shift {;
    .bits_counter = .shift_count;

    ~result_mantissa_shift = []; // reset mantissa

    while .bits_counter < 23 {;
        ~result_mantissa_shift[.bits_counter] = ~bool_float_mantissa[.bits_counter - .shift_count];
        .bits_counter++;
    }
}

//def add_mantissa:


def add_float: ~add_float_1, ~add_float_2, *~add_float_result {;

    .exponent_1 = get_exponent: ~add_float_1;
    .exponent_2 = get_exponent: ~add_float_2;

    ~mantissa_1 = [];
    ~mantissa_2 = [];

    get_mantissa: ~add_float_1, ~mantissa_1;
    get_mantissa: ~add_float_2, ~mantissa_2;


    // set the exponent to the max exponent

    .exponent_diff = 0;
    .exponent = 0;

    // if exponent_1 == exponent_2, it is the else block but the exponent_diff is 0.

    if .exponent_1 < .exponent_2 {;
        .exponent = .exponent_2;
        .exponent_diff = .exponent_2 - .exponent_1;
        shift_right_mantissa: ~mantissa_1, .exponent_diff, ~mantissa_1;
    } else {;
        .exponent = .exponent_1;
        .exponent_diff = .exponent_1 - .exponent_2;
        shift_right_mantissa: ~mantissa_2, .exponent_diff, ~mantissa_2;
    }

    // add the mantissa
    // To add later: the sign of float

    // not implemented yet

}



