import importlib
from types import ModuleType

REAGENTS: dict[str, str] = {
    "pandas": "Data manipulation ready",
    "numpy": "Numerical computation ready",
}


def load_reagent(name: str) -> ModuleType | None:
    try:
        return importlib.import_module(name)
    except ImportError:
        return None


def check_reagents() -> list[str]:
    missing: list[str] = []
    print("Checking dependencies:")
    for name, description in REAGENTS.items():
        module = load_reagent(name)
        if module is None:
            print(f"[MISSING] {name} - not installed")
            missing.append(name)
        else:
            version = str(getattr(module, "__version__", "unknown"))
            print(f"[OK] {name} ({version}) - {description}")
    return missing


def explain_pip_vs_poetry() -> None:
    print("pip vs Poetry:")
    print("requirements.txt declares what to install; "
          "pip resolves it at install time.")
    print("pyproject.toml declares the same constraints, "
          "and Poetry pins the resolved")
    print("versions in poetry.lock so every install is identical.")


def show_install_help(missing: list[str]) -> None:
    print(f"Missing reagents: {', '.join(missing)}")
    print("To install them with pip:")
    print(" pip install -r ex0/requirements.txt")
    print("To install them with Poetry:")
    print(" cd ex0 && poetry install")
    print(" poetry run python loading.py")


def main() -> None:
    print("REAGENT STATUS: Loading reagents...")
    print()
    missing = check_reagents()
    print()
    explain_pip_vs_poetry()
    print()
    if missing:
        show_install_help(missing)
    else:
        print("All reagents present and accounted for.")


if __name__ == "__main__":
    main()
