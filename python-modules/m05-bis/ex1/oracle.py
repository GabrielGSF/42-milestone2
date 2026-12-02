import os

try:
    from dotenv import load_dotenv
    DOTENV_AVAILABLE = True
except ImportError:
    DOTENV_AVAILABLE = False

HERE = os.path.dirname(os.path.abspath(__file__))
ENV_FILE = os.path.join(HERE, ".env")
GITIGNORE_FILE = os.path.join(HERE, ".gitignore")

VALID_MODES = ("development", "production")
SECRET_KEYS = ("DATABASE_URL", "API_KEY")

DEFAULTS: dict[str, dict[str, str]] = {
    "development": {
        "DATABASE_URL": "sqlite:///matrix_dev.db",
        "LOG_LEVEL": "DEBUG",
        "ZION_ENDPOINT": "http://localhost:8080",
    },
    "production": {
        "LOG_LEVEL": "INFO",
    }
}


def load_env_file() -> bool:
    if not DOTENV_AVAILABLE:
        print("WARNING: python-dotenv is not installed, "
              "the .env file is ignored.")
        print("	pip install -r ex1/requirements.txt")
        return False
    if not os.path.isfile(ENV_FILE):
        return False
    return load_dotenv(ENV_FILE, override=False)


def read_mode(warnings: list[str]) -> str:
    mode = os.environ.get("MATRIX_MODE", "").strip().lower()
    if mode == "":
        warnings.append("MATRIX_MODE not set, defaulting to development")
        return "development"
    if mode not in VALID_MODES:
        warnings.append(f"MATRIX_MODE '{mode}' is invalid. "
                        "defaulting to development")
        return "development"
    return mode


def read_config(mode: str, warnings: list[str]) -> dict[str, str | None]:
    keys = ("DATABASE_URL", "API_KEY", "LOG_LEVEL", "ZION_ENDPOINT")
    config: dict[str, str | None] = {}
    for key in keys:
        value = os.environ.get(key)
        if value is None or value.strip() == "":
            value = DEFAULTS[mode].get(key)
            if value is None:
                warnings.append(f"{key} is missing")
            else:
                warnings.append(f"{key} not set, using default")
        config[key] = value
    return config


def describe_database(url: str | None) -> str:
    if url is None:
        return "Not configured"
    if url.startswith("sqlite") or "localhost" in url or "127.0.0.1" in url:
        return "Connected to local instance"
    return "Connected to remote instance"


def show_config(mode: str, config: dict[str, str | None]) -> None:
    print("Configuration loaded:")
    print(f"Mode: {mode}")
    print(f"Database: {describe_database(config['DATABASE_URL'])}")
    api = "Authenticated" if config["API_KEY"] else "Not configured"
    print(f"API Access: {api}")
    print(f"Log Level: {config['LOG_LEVEL']}")
    network = "Online" if config["ZION_ENDPOINT"] else "Offline"
    print(f"Remote Network: {network}")


def production_checks(config: dict[str, str | None]) -> list[str]:
    problems: list[str] = []
    if describe_database(config["DATABASE_URL"]).endswith("local instance"):
        problems.append("Production is pointing at a local database")
    if config["LOG_LEVEL"] == "DEBUG":
        problems.append("DEBUG logging in production may leak secrets")
    for key in SECRET_KEYS:
        if not config[key]:
            problems.append(f"{key} is required in production")
    return problems


def secrets_in_source(config: dict[str, str | None]) -> bool:
    with open(os.path.abspath(__file__), encoding="utf-8") as source:
        code = source.read()
    defaults = {v for mode in DEFAULTS.values() for v in mode.values()}
    for key in SECRET_KEYS:
        value = config[key]
        if value and value not in defaults and value in code:
            return True
    return False


def env_ignored_by_git() -> bool:
    if not os.path.isfile(GITIGNORE_FILE):
        return False
    with open(GITIGNORE_FILE, encoding="utf-8") as gitignore:
        lines = [line.strip() for line in gitignore]
    return ".env" in lines or "/.env" in lines


def security_check(config: dict[str, str | None]) -> None:
    print("Configuration security check:")
    if secrets_in_source(config):
        print("[WARNING] A secret value is hardcoded in the source")
    else:
        print("[OK] No hardcoded secrets detected")
    if env_ignored_by_git():
        print("[OK] .env file properly ignored by git")
    else:
        print("[WARNING] .env is not listed in ex1/.gitignore")
    print("[OK] Production overrides available")


def main() -> None:
    print("ORACLE STATUS: Consulting the configuration...")
    print()
    from_file = load_env_file()
    source = ".env file" if from_file else "environment / defaults"
    print(f"Configuration source: {source}")
    print()

    warnings: list[str] = []
    mode = read_mode(warnings)
    config = read_config(mode, warnings)
    show_config(mode, config)
    print()

    if warnings:
        print("Missing configuration:")
        for warning in warnings:
            print(f"[WARNING] {warning}")
        print()

    if mode == "production":
        problems = production_checks(config)
        print("Production readiness:")
        if problems:
            for problem in problems:
                print(f"[ERROR] {problem}")
        else:
            print("[OK] Ready to serve the real world")
        print()

    security_check(config)
    print()
    print("The Oracle sees all configurations.")


if __name__ == "__main__":
    main()
