// Library for read / write advanced value on RAM

import "memory/memory.sma";

.byte_read = 0;
.byte = 0;

def read_advanced: .address_advanced_1, .address_advanced_2, *~string_read_advanced{;

    .byte = 0;

    while .byte != ADVANCED_LEN {;
        .byte_read = read_simple: .address_advanced_1, .address_advanced_2 + .byte;
        ~string_read_advanced[.byte] = .byte_read;

        .byte++;

    }
}

def write_advanced: .address_advanced_1_write, .address_advanced_2_write, ~string_write_advanced{;

    .byte = 0;

    while .byte != ADVANCED_LEN {;
        write_simple: .address_advanced_1_write, .address_advanced_2_write + .byte, ~string_write_advanced[.byte];

        .byte++;
    }
}
