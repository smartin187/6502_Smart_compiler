// lib for make advanced value 2D, as:
// [[1, 2], [3, 4]] // list of list
// ["AA", "BB"] // list of string
// [l1000, l2000] // list of long int

// ~~~~~~~~ Change this 2 lines if you need another length of advanced value ~~~~~~~~
compiletime define ADVANCED_INTERNAL_LEN to 2;
compiletime advanced min 22;    // ADVANCED_INTERNAL_LEN * advanced length if need the same length of x and y (the same length of advanced value and of the value on the advanced value)
                                // If you need to have a different length of x and y, you can change this value.
                                // Default: 22, so the x and y have different length.
// ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.first_index = 0;

def get_advanced_2d: ~advanced_2d_get, .advanced_2d_x_get, .advanced_2d_y_get {;
    .first_index = .advanced_2d_x_get * ADVANCED_INTERNAL_LEN;
    .first_index = .first_index + .advanced_2d_y_get;

    .value_result =  ~advanced_2d_get[.first_index];

    return .value_result;
}

def set_advanced_2d: *~advanced_2d_set, .advanced_2d_x_set, .advanced_2d_y_set, .value {;
    .first_index = .advanced_2d_x_set * ADVANCED_INTERNAL_LEN;
    .first_index = .first_index + .advanced_2d_y_set;

    ~advanced_2d_set[.first_index] = .value;
}

def get_advanced_2d_base: ~advanced_2d_get_base, .advanced_2d_x_get_base, *~res {;  // return the advanced value from an index
    ~res = [];
    .first_index = .advanced_2d_x_get_base * ADVANCED_INTERNAL_LEN;

    .counter = 0;
    .tmp_value = 0;

    for .advanced_counter in |.first_index|ADVANCED_INTERNAL_LEN + .first_index|1| {;
        .tmp_value = ~advanced_2d_get_base[.advanced_counter];
        ~res[.counter] = .tmp_value;
        .counter++;
    }
}

def set_advanced_2d_base: *~advanced_2d_set_base, .advanced_2d_x_set_base, ~value_base {;  // set the advanced value from an index
    .first_index = .advanced_2d_x_set_base * ADVANCED_INTERNAL_LEN;

    .counter = 0;
    .tmp_value = 0;

    for .advanced_counter_base in |.first_index|ADVANCED_INTERNAL_LEN + .first_index|1| {;
        .tmp_value = ~value_base[.counter];
        ~advanced_2d_set_base[.advanced_counter_base] = .tmp_value;
        .counter++;
    }
}
