from calendar_agent import config


def main() -> None:
    # Touch config to confirm environment loading works without using any secrets.
    _ = config.APP_TIMEZONE
    print("Calendar Agent project initialized successfully.")


if __name__ == "__main__":
    main()
