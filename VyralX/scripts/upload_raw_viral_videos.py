"""Legacy entry point. Publish reviewed videos through the VyralX queue."""


def upload_all_raw():
    raise SystemExit("Direct uploads disabled. Review the render in VyralX and approve its publish job.")


if __name__ == "__main__":
    upload_all_raw()
