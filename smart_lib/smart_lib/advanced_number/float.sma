// THIS LIB NOT WORK NOW
// PLEASE WAIT FOR AN UPDATE...

// // 1     01011110 11000000000000000000000
// // signe exponent mantissa

// // 10101111 01100000 00000000 00000000
// // byte 0   byte 1   byte 2   byte 3

// //compiletime debug True;

// compiletime define MANTISSA_LEN to 24;
// compiletime define MANTISSA_MAX to 23; // MANTISSA_LEN - 1
// compiletime advanced min 24;

// def get_bits_from_simple: .simple_value, *~result_bits {;
//     // get an advanced value of boolean with the bits of simple value (for exemple: 0b10101010 -> [True, False, True, False, True, False, True, False])
//     .bits_counter = 0;
//     ~result_bits = [];

//     while .bits_counter < 8 {;
//         .bit = .simple_value % 2;
//         .simple_value = .simple_value - .bit;
//         .simple_value = .simple_value / 2;
//         ~result_bits[7 - .bits_counter] = .bit;
//         .bits_counter++;
//     }
// }

// // this byte variable can be used by some function...
// ~byte_0 = [];
// ~byte_1 = [];
// ~byte_2 = [];
// ~byte_exponent = [];

// def get_exponent: ~float_exponent{;
//     // the exponent with IEEE 754 on 32 bit are 8 bit, from 1 to 9
//     ~byte_0 = [];
//     ~byte_1 = [];

//     ~byte_exponent = [];

//     get_bits_from_simple: ~float_exponent[0], ~byte_0;
//     get_bits_from_simple: ~float_exponent[1], ~byte_1;

//     print: "BYTE 0: ";
//     for .a in ~byte_0 {;
//         print: .a + '0';
//     }
//     print: "\r";
//     print: "BYTE 1: ";
//     for .b in ~byte_1 {;
//         print: .b + '0';
//     }
//     print: "\r";

//     .bits_counter = 1;
//     while .bits_counter < 8 {;
//         ~byte_exponent[.bits_counter-1] = ~byte_0[.bits_counter];
//         .bits_counter++;
//     }

//     ~byte_exponent[7] = ~byte_1[0];

//     .bits_counter = 0;
//     .exponent_tmp = 0;
//     while .bits_counter < 8 {;
//         .exponent_tmp = .exponent_tmp * 2;
//         .exponent_tmp = .exponent_tmp + ~byte_exponent[.bits_counter];
//         .bits_counter++;
//     }

//     return .exponent_tmp;
// }

// def get_mantissa: ~float_mantissa, *~result_mantissa {; // mettre le 1 caché ???
//     // get the mantissa from a float
//     ~byte_0 = [];
//     ~byte_1 = [];
//     ~byte_2 = [];

//     // the mantissa with IEEE 754 32 bits are on 23, from 9 to 31

//     get_bits_from_simple: ~float_mantissa[1], ~byte_0;
//     get_bits_from_simple: ~float_mantissa[2], ~byte_1;
//     get_bits_from_simple: ~float_mantissa[3], ~byte_2;

//     ~result_mantissa = []; // reset the mantissa

//     // set the bit of first byte
//     ~result_mantissa[0] = True; // set the hidden 1

//     .bits_counter = 1;
//     while .bits_counter < 8 {;
//         ~result_mantissa[.bits_counter] = ~byte_0[.bits_counter];
//         .bits_counter++;
//     }

//     // set the bit of second and third byte
//     .bits_counter = 0;
//     while .bits_counter < 8 {;
//         ~result_mantissa[8 + .bits_counter] = ~byte_1[.bits_counter];
//         ~result_mantissa[16 + .bits_counter] = ~byte_2[.bits_counter];
//         .bits_counter++;
//     }
// }

// def shift_right_mantissa: ~bool_float_mantissa, .shift_count, *~result_mantissa_shift {;
//     .bits_counter = .shift_count;

//     ~result_mantissa_shift = []; // reset mantissa

//     while .bits_counter < MANTISSA_LEN {;
//         ~result_mantissa_shift[.bits_counter] = ~bool_float_mantissa[.bits_counter - .shift_count];
//         .bits_counter++;
//     }
// }

// def add_mantissa: ~add_mantissa_1, ~add_mantissa_2, *~add_mantissa_result {;
//     // sum the 2 mantissa.
//     // return 1 if need to increment exponent.

//     .bits_counter = 0;

//     .carry = 0;

//     while .bits_counter < MANTISSA_LEN {;
//         .current_sum = .carry + ~add_mantissa_1[MANTISSA_MAX - .bits_counter] + ~add_mantissa_2[MANTISSA_MAX - .bits_counter];
//         ~add_mantissa_result[MANTISSA_MAX - .bits_counter] = .current_sum % 2;

//         .carry = .current_sum >= 2;

//         .bits_counter++;
//     }

//     return .carry; // return 1 if need to increment exponent.
// }


// def add_float: ~add_float_1, ~add_float_2, *~add_float_result {;

//     .exponent_1 = get_exponent: ~add_float_1;
//     .exponent_2 = get_exponent: ~add_float_2;

//     ~mantissa_1 = [];
//     ~mantissa_2 = [];

//     get_mantissa: ~add_float_1, ~mantissa_1;
//     get_mantissa: ~add_float_2, ~mantissa_2;


//     // set the exponent to the max exponent

//     .exponent_diff = 0;
//     .exponent = 0;

//     // if exponent_1 == exponent_2, it is the else block but the exponent_diff is 0.

//     if .exponent_1 == .exponent_2 {;
//         .exponent = .exponent_1;
//     }
//     elif .exponent_1 < .exponent_2 {;
//         .exponent = .exponent_2;
//         .exponent_diff = .exponent_2 - .exponent_1;
//         shift_right_mantissa: ~mantissa_1, .exponent_diff, ~mantissa_1;
//     } else {;
//         .exponent = .exponent_1;
//         .exponent_diff = .exponent_1 - .exponent_2;
//         shift_right_mantissa: ~mantissa_2, .exponent_diff, ~mantissa_2;
//     }

//     // add the mantissa
//     // To add later: the sign of float


//     .increment_exponent = add_mantissa: ~mantissa_1, ~mantissa_2, ~add_mantissa_result;

//     if .increment_exponent {;
//         shift_right_mantissa: ~add_mantissa_result, 1, ~add_mantissa_result; // shift right the mantissa result
//         ~add_mantissa_result[0] = True; // set the hidden 1
//         .exponent++;
//     }

//     print: .exponent_1 + '0';
//     print: .exponent_2 + '0';
//     print: .exponent + '0';
//     print: "\r";
//     print: "MANTISSA 1: ";
//     for .i in ~mantissa_1 {;
//         print: .i + '0';
//     }
//     print: "\r";
//     print: "MANTISSA 2: ";
//     for .j in ~mantissa_2 {;
//         print: .j + '0';
//     }
//     print: "\r";
//     print: "MANTISSA RESULT: ";
//     for .k in ~add_mantissa_result {;
//         print: .k + '0';
//     }
//     //.exponent = .exponent + .increment_exponent;

//     // convert the list of boolean to the float with IEEE 754 32 bits

//     ~add_float_result = []; // reset the float result

//     // byte 0 (signe and 7/8 exponent)

//     .sign = 0; // not implemented yet

//     .result_byte_0 = 0;
//     .result_byte_0 = 128 * .sign;  // set the sign in the bit 0

//     .exponent_temp = .exponent / 2;   // take only the 7/8 bit of exponent
//     .result_byte_0 = .result_byte_0 + .exponent_temp;

//     // byte 1 (the rest of the exponent and the 7/23 bit of mantissa)

//     .result_byte_1 = 0;

//     .bit_counter = 0;
//     while .bit_counter < 7 {; // mettre 7 au lieu de 8 ???  // set the 7/23 bit of mantissa in the byte 1
//         .result_byte_1 = .result_byte_1 * 2;
//         .result_byte_1 = .result_byte_1 + ~add_mantissa_result[.bit_counter + 1]; // skip the hidden 1
//         .bit_counter++;
//     }

//     .exponent_temp = .exponent % 2; // take the last bit of exponent
//     .exponent_temp = .exponent_temp * 128; // set the last bit of exponent in the bit 0

//     .result_byte_1 = .result_byte_1 + .exponent_temp; // set the last bit of exponent in the bit 0

//     // byte 2 (8/23 bit of mantissa)
//     .result_byte_2 = 0;

//     .bit_counter = 7;
//     while .bit_counter < 15 {;  // set the 8/23 bit of mantissa in the byte 2
//         .result_byte_2 = .result_byte_2 * 2;
//         .result_byte_2 = .result_byte_2 + ~add_mantissa_result[.bit_counter + 1];
//         .bit_counter++;
//     }

//     // byte 3 (15/23 bit of mantissa)
//     .result_byte_3 = 0;

//     .bit_counter = 15;
//     while .bit_counter < MANTISSA_MAX {;  // set 8/23 bit (the last bit) of mantissa in the byte 3
//         .result_byte_3 = .result_byte_3 * 2;
//         .result_byte_3 = .result_byte_3 + ~add_mantissa_result[.bit_counter + 1];
//         .bit_counter++;
//     }

//     // put the result in the float result
//     ~add_float_result[0] = .result_byte_0;
//     ~add_float_result[1] = .result_byte_1;
//     ~add_float_result[2] = .result_byte_2;
//     ~add_float_result[3] = .result_byte_3;
// }
