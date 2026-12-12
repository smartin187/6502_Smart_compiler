def readkeys: *~line, .end {;
    .counter = 0;
    while .counter != ADVENCED_LEN {;
        ~line[.counter] = input:;


        if ~line[.counter] == .end {;
            break;
        }


        .counter++;
    }
}
