import "smart_lib/global_lib/assembly/advanced_operation.sma";
import "smart_lib/global_lib/assembly/simple_operation.sma";

def add_long_int: ~long_int_1, ~long_int_2, ~result_long_int {;
    // sum long_int_1 to long_int_2

    .byte_counter = ADVANCED_LEN - 1;
    .carry = 0;

    while .byte_counter != 255 {;

        .byte_1 = ~long_int_1[.byte_counter];
        .byte_2 = ~long_int_2[.byte_counter];
        ~result_long_int[.byte_counter] = .byte_1 + .byte_2 + .carry;

        if ~result_long_int[.byte_counter] < .byte_1 {;
            .carry = 1;
        }
        elif ~result_long_int[.byte_counter] < .byte_2 {;
            .carry = 1;
        }
        else {;
            .carry = 0;
        }
        .byte_counter--;
    }
}