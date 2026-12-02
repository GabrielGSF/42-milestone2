import sys
import os
import site


def in_virtual_env() -> bool:
    return sys.prefix != sys.base_prefix


def site_packages_paths() -> list[str]:
    return site.getsitepackages()


def show_open_laboratory() -> None:
    print("LABORATORY STATUS: You are working in the open")
    print(f"Current Python: {sys.executable}")
    print("Virtual Environment: None detected")
    print()
    print("WARNING: You are in the global environment!")
    print("Every reagent you install here leaks into the whole system.")
    print()
    print("Global reagent installation path:")
    for path in site_packages_paths():
        print(f" {path}")
    print()
    print("To seal the laboratory, run:")
    print("python3 -m venv lab_env")
    print("source lab_env/bin/activate  # On Unix")
    print("lab_env\\Scripts\\activate   # On Windows")
    print()
    print("Then run this program again.")


def show_sealed_laboratory() -> None:
    env_path = sys.prefix
    env_name = os.path.basename(os.environ.get("VIRTUAL_ENV", env_path))
    print("LABORATORY STATUS: The laboratory is sealed")
    print(f"Current Python: {sys.executable}")
    print(f"Virtual Environment: {env_name}")
    print(f"Environment Path: {env_path}")
    print()
    print("SUCCESS: You are working in an isolated environment!")
    print("Safe to install reagents without affecting")
    print("the global system.")
    print()
    print("Reagent installation path:")
    for path in site_packages_paths():
        print(f" {path}")
    print()
    print("Global installation path (untouched):")
    print(f" Base Python: {sys.base_prefix}")


def main() -> None:
    if in_virtual_env():
        show_sealed_laboratory()
    else:
        show_open_laboratory()


if __name__ == "__main__":
    main()
