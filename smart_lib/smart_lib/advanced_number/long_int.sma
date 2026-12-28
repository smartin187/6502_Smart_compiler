def add_long_int: ~long_int_1, ~long_int_2, *~result_long_int {;
    // sum long_int_1 to long_int_2

    .byte_counter = ADVANCED_LEN - 1;
    .carry = 0;

    while .byte_counter != 255 {;
        .old_carry = .carry;

        .byte_1 = ~long_int_1[.byte_counter];
        .byte_2 = ~long_int_2[.byte_counter];
        .result = .byte_1 + .byte_2 + .carry;
        ~result_long_int[.byte_counter] = .result;

        .carry = 0;
        // special case:
        if .byte_1 == 0xFF {;
            if .byte_2 == 0xFF {;
                if .old_carry == 1 {;
                    .carry = 1;
                }
            }
        }


        if .result < .byte_1 {;
            .carry = 1;
        }
        if .result < .byte_2 {;
            .carry = 1;
        }

        .byte_counter--;
    }
}

def twos_complement_long_int: ~long_int, *~result_long_int_tow_complement {;
    .byte_counter = ADVANCED_LEN - 1;
    .carry = 1;

    while .byte_counter != 255 {;
        .byte_value = ~long_int[.byte_counter];

        if .carry == 1 {;
            if .byte_value == 0 {;
                ~result_long_int_tow_complement[.byte_counter] = 0;
            } else {;
                ~result_long_int_tow_complement[.byte_counter] = 255 - .byte_value + 1;
                .carry = 0;
            }
        } else {;
            ~result_long_int_tow_complement[.byte_counter] = 255 - .byte_value;
        }

        .byte_counter--;
    }
}
