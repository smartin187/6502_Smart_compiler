# -*- coding: utf-8 -*-

"""
This module have the class Updater for check if an update is avalable.
"""
import tkinter as tk
from tkinter import messagebox
import webbrowser

class AutoUpdateError(Exception):
    """Exception for the auto updater."""

class Updater:
    """Class for test if update are avalable."""

    def __init__(self, version:str):
        self.version = self.parse_version(version)
        self.latest_version = None

    def parse_version(self, version: str) -> list[int] | None:
        """Take the version on string and return a list of int of the version or None if the version is not valid."""
        if version.startswith("v."):
            version = version[2:]

        elif version.startswith("v"):
            version = version[1:]

        version_list = version.split(".")
        if len(version_list) != 3:
            return

        try:
            version_list = [int(i) for i in version_list]
        except ValueError:
            return

        return version_list

    def check_for_update(self) -> bool:
        """Return True if update are avalable, False else.
        Can raise AutoUpdateError if probleme during the update test."""
        try:
            import requests

            url = "https://api.github.com/repos/smartin187/6502_Smart_compiler/tags"

            response = requests.get(url, params={"per_page": 100}, timeout=30)
            response.raise_for_status()

            version_avalable = []

            for tag in response.json():
                base_version = self.parse_version(tag["name"])

                if base_version is None:  # uknow format, for exemple beta-1.0.0
                    continue

                version = base_version

                version_avalable.append(version)

            max_version = self.version
            for version in version_avalable:
                if version > max_version:
                    max_version = version

            if max_version == self.version:  # They are not most recent version
                return False

            self.latest_version = max_version

            return True

        except ImportError:
            raise AutoUpdateError("Missing dependencie: requests. Please install it: pip install requests")
        except requests.exceptions.ConnectionError as e:
            raise AutoUpdateError(f"Unable to connect: {str(e)}")

    def show_update_text(self) -> None:
        """Show a text to inform the user that an update is avalable."""
        print(f"""An update is avalable!

\tYour current version is {'.'.join(map(str, self.version))}.
\tThe latest version is {'.'.join(map(str, self.latest_version))}.
\tPlease visit the GitHub release page for download the latest version.
\t\thttps://github.com/smartin187/6502_Smart_compiler/releases
        """)
        open_web = input("Open the release page in your web browser? (Y/n): ").lower()

        if open_web == "y" or open_web == "":
            webbrowser.open("https://github.com/smartin187/6502_Smart_compiler/releases")

    def show_update_graphical(self, master:tk.Tk) -> None:
        """Show a graphical window to inform the user that an update is avalable."""

        window_update = tk.Toplevel(master)
        window_update.title("Update avalable")

        text_update = tk.Label(window_update, text=f"""An update is avalable!
Your current version is {'.'.join(map(str, self.version))}.
The latest version is {'.'.join(map(str, self.latest_version))}.

Please visit the GitHub release page for download the latest version.
""")
        text_update.pack(padx=10, pady=10)

        button_update = tk.Button(
            window_update,
            text="Go to release page",
            command=lambda: webbrowser.open("https://github.com/smartin187/6502_Smart_compiler/releases"),
            font="bold"
        )
        button_update.pack(padx=10, pady=10)

        button_exit = tk.Button(window_update, text="Close", command=window_update.destroy)
        button_exit.pack(padx=10, pady=10)

        window_update.grab_set()
        window_update.wait_window()

    def show_not_update(self, graphical: bool = False) -> None:
        """Show to the user to no updates are avalable. If graphical is False, show in console, else show in a graphical window (tkinter messagebox)."""

        if graphical:
            messagebox.showinfo("No updates avalable", "No updates are avalable...")
        else:
            print("No updates are avalable...")

