# Download Smart

> Thank you for downloading Smart!

Read the [readme](https://github.com/smartin187/6502_Smart_compiler/blob/master/README.md) for more information about Smart. See also the [license](https://github.com/smartin187/6502_Smart_compiler/blob/master/LICENSE.md)

## Available platforms

| OS \ Arch | x64 (AMD64) | ARM64 |
|-----------------------|-----|-------|
| Linux (Debian/Ubuntu) | `smart-compiler-emulator_x.x.x_Linux-amd64.deb` | `smart-compiler-emulator_x.x.x_Linux-arm64.deb` |
| Linux (other) | `Smart_Linux-amd64.zip` | `Smart_Linux-arm64.zip` |
| Windows | `smart-windows-AMD64.zip` | _Not supported_ ; use [`other platforms`](#for-other-platforms) |
| [Other platforms](#for-other-platforms) | Source code (zip) ; use python 3.13 for run. | Source code (zip) ; use python 3.13 for run. |

## How install ?

## For `Linux (Debian/Ubuntu)`

1) Download the `.deb` file for your architecture (x64/ARM64).
2) Install the package:
   - Open the package on your (graphical) package manager or file manager and install it.
   - If you don't have a graphical package manager, use:
```bash
sudo dpkg -i smart-compiler-emulator_x.x.x_Linux-amd64.deb  # for x64
# or
sudo dpkg -i smart-compiler-emulator_x.x.x_Linux-arm64.deb  # for ARM64
```

## For `Linux (other)`

1) Download the `.zip` file and extract it.
2) You can run Smart compiler and emulator direcltly on the extracted folder:
   - file `smart_emulator_Linux-...` for the emulator
   - file `smart_compiler_Linux-...` for the compiler

3) _If you need to install the Smart libraries_, see [install the libraries](#install-the-smart-libraries).

## For `Windows`

> Note: Smart for Windows is only avalable on X64 (AMD64). For ARM64, see [other platforms](#for-other-platforms).

1) Download the `.zip` file and extract it.
2) You can run Smart compiler and emulator direcltly on the extracted folder:
    - file `smart-compiler-windows_AMD64.exe` for the compiler
    - file `smart-emulator-windows_AMD64.exe` for the emulator

3) _If you need to install the Smart libraries_, see [install the libraries](#install-the-smart-libraries).

### For `Other platforms`

1) Get the source code. Download the source code (as zip file or do a git clone).
2) Extract the zip file (skip this step if you did a git clone).
3) Install Python 3.13 (or higher).
4) You can run Smart:

**For run the compiler:**
```bash
python main.py --help
python main.py your_program.sma
```

**For run the emulator:**
```bash
python smart_emulator.py --help
python smart_emulator.py # Open the GUI
python smart_emulator.py your_program.sma
```

5) _If you need to install the Smart libraries_, see [install the libraries](#install-the-smart-libraries).

### Install the Smart libraries

Optional: if you need the Smart libraries:
  - On the zip file or on the clone, find the `smart_lib` folder.
  - If your OS is supported by Smart (Linux or Windows), copy the `smart_lib` to the path of library. You know the path with:
```bash
python main.py --show-lib-path
```
Copy the `smart_lib` to the path.
If your OS is not supported by Smart, you can't use the path of library, but for use the library, copy the `smart_lib` folder in any path, and for import a library, use the absolute path of the library.