"""Legacy direct publishing is disabled. Submit the render via /api/publish."""


def main():
    raise PermissionError("Use /api/publish and obtain explicit YouTube owner approval")


if __name__ == "__main__":
    main()
