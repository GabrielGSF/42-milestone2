#! /usr/bin/python3

def secure_archive(file_name: str, action: str = "r",
                   content: str = "") -> tuple[bool, str]:
    if action not in ("r", "w"):
        return (False, f"Invalid action: '{action}' (use 'r' or 'w')")
    try:
        with open(file_name, action) as file:
            if action == "r":
                return (True, file.read())
            file.write(content)
            return (True, "Content successfully written to file")
    except OSError as e:
        return (False, str(e))


if __name__ == "__main__":
    print("=== Cyber Archives Security ===")

    print("Using 'secure_archive' to read from a nonexistent file:")
    print(secure_archive("/not/existing/file"))

    print("Using 'secure_archive' to read from an inaccessible file:")
    print(secure_archive("/etc/master.passwd"))

    print("Using 'secure_archive' to read from a regular file:")
    result = secure_archive("ancient_fragment.txt")
    print(result)

    print("Using 'secure_archive' to write previous content to a new file:")
    if result[0]:
        print(secure_archive("vault_copy.txt", "w", result[1]))
