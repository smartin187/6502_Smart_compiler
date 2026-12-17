# -*- coding: utf-8 -*-

"""
Main module of Smart compiler.

Copyright (c) 2026 smartin187 Apache License, Version 2.0. See LICENSE.md file.
"""

######################################
#                                    #
#  #####  #   #   ###   ####   ##### #
# #       ## ##  #   #  #   #    #   #
# #       # # #  #   #  #   #    #   #
#  #####  # # #  #####  ####     #   #
#       # #   #  #   #  # #      #   #
#       # #   #  #   #  #  #     #   #
#  #####  #   #  #   #  #   #    #   #
#                                    #
#           for 6502 processor       #
######################################

import sys
import traceback
from smart_compiler import SmartError, CompileError, compile_smart, configure_log
from compiler_tool import compiler_data_run
import logging

from compiler_tool import smart_info

if "--help" in sys.argv:
    print(smart_info.SMART_HELP["smart_compiler"])
    sys.exit(0)
elif "--version" in sys.argv:
    print(smart_info.SMART_VERSION)
    sys.exit(0)
elif "--show-lib-path" in sys.argv:
    from compiler_tool.import_tool import show_path_lib
    show_path_lib()
    sys.exit(0)

if "--show-update" in sys.argv:
    import auto_updater

    try:
        update = auto_updater.Updater(smart_info.SMART_VERSION)
        if update.check_for_update():
            update.show_update_text()
            sys.exit(0)

        else:
            update.show_not_update()
            sys.exit(0)
    except auto_updater.AutoUpdateError as e:
        logging.critical(f"Error during update check: {e}")
        sys.exit(1)

    except KeyboardInterrupt:
        logging.critical(f"User keyboard interrupt during update check.")
        sys.exit(1)

    except Exception as e:
        logging.critical(f"Unexpected error during update check: {e}")
        sys.exit(1)

if "--verbose" in sys.argv:
    sys.argv.remove("--verbose")
    configure_log(level=logging.INFO, force=True)
    logging.info("Run compiler with the verbose mode.")

if "--optimize" in sys.argv:    # the optimize mode find expression who can be computed at compiletime
    sys.argv.remove("--optimize")
    compiler_data_run.optimize_mode = True
    logging.info("Run compiler with the optimize mode.")

if "--show-licence" in sys.argv:
    print(smart_info.LICENCE["licence"], smart_info.LICENCE["text"], sep="\n")
    sys.exit(0)

regroup_number = 8

for arg in sys.argv:
    if arg.startswith("--regroup="):
        try:
            regroup_number = int(arg.split("=")[1])
        except:
            logging.critical("Error: regroup number must be an integer")
            sys.exit(1)

        if regroup_number < 1 and regroup_number != -1:
            logging.critical("Error: regroup number must be greater than 0, or -1 for no regroup.")
            sys.exit(1)

        sys.argv.remove(arg)
        break

for arg in sys.argv:
    if arg.startswith("--advanced-len="):
        try:
            advanced_len = int(arg.split("=")[1])
        except:
            logging.critical("Error: advanced length must be an integer")
            sys.exit(1)

        if advanced_len > 255 or advanced_len < 1:
            logging.critical("Error: advanced length can't be over 255 or under 1.")
            sys.exit(1)

        logging.info(f"Set the advanced value lenght to {advanced_len}.")

        compiler_data_run.set_advanced_value_len(advanced_len)

        sys.argv.remove(arg)
        break

entry_point = 0x400

for arg in sys.argv:
    if arg.startswith("--entry-point="):
        try:
            address = arg.split("=")[1]
            if not address.startswith("0x"):
                logging.critical("Error: entry point must be an hexadecimal integer, as 0x....")
                sys.exit(1)

            address = address[2:]

            entry_point = int(address, 16)

            if entry_point < 0 or entry_point > 0xFFFF:
                logging.critical("Error: entry point must be an hexadecimal integer between 0x0000 and 0xFFFF")
                sys.exit(1)

        except:
            logging.critical("Error: entry point must be an hexadecimal integer")
            sys.exit(1)

        sys.argv.remove(arg)
        break

if "--bin" in sys.argv: # make a binary file
    sys.argv.remove("--bin")

    bin_file = True

else:
    bin_file = False

if len(sys.argv) == 1:
    logging.critical("Error: no source was givent")
    sys.exit(1)

try:
    compile_smart(
        sys.argv[1],
        sys.argv,
        entry_point,
        bin_outpout_file=bin_file,
        regroup_bytes=regroup_number,
        first_call=True
    )
except SmartError:
    sys.exit(1)

except KeyboardInterrupt:
    logging.critical("User keyboard interrupt")

except CompileError:
    sys.exit(1)

except:
    logging.critical("Error during build")
    print(traceback.format_exc())
    sys.exit(1)
