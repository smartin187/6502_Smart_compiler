// Library for read / write advenced value on RAM

import "memory/memory.sma";

.byte_read = 0;
.byte = 0;

def read_advenced: .address_advenced_1, .address_advenced_2, *~string_read_advenced{;

    .byte = 0;

    while .byte != ADVENCED_LEN {;
        .byte_read = read_simple: .address_advenced_1, .address_advenced_2 + .byte;
        ~string_read_advenced[.byte] = .byte_read;

        .byte++;

    }
}

def write_advenced: .address_advenced_1_write, .address_advenced_2_write, ~string_write_advenced{;

    .byte = 0;

    while .byte != ADVENCED_LEN {;
        write_simple: .address_advenced_1_write, .address_advenced_2_write + .byte, ~string_write_advenced[.byte];

        .byte++;
    }
}
