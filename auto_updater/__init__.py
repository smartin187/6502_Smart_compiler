class AutoUpdateError(Exception):
    pass

class Updater:
    """Class for test if update are avalable."""

    def __init__(self, version:str):
        self.version = version.split(".")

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
                base_version = tag["name"]
                if base_version.startswith("v."):
                    base_version = base_version[2:]
                elif base_version.startswith("v"):
                    base_version = base_version[1:]
                else:       # uknow format
                    continue

                version = base_version.split(".")

                if len(version) != 3:
                    continue

                elif not(version[0].isdigit() and version[1].isdigit() and version[2].isdigit()):
                    continue

                version_avalable.append(version)

            max_version = self.version
            for version in version_avalable:
                if version > max_version:
                    max_version = version

            if max_version == self.version:  # They are not most recent version
                return False

            return True

        except ImportError:
            raise AutoUpdateError("Missing dependencie: requests. Please install it: pip install requests")
        except requests.exceptions.ConnectionError as e:
            raise AutoUpdateError(f"Unable to connect: {str(e)}")


