from uuid import uuid4
from src.model.factory import create_provider
from src.config.settings import get_settings
from src.logging.logger import log


def main() -> None:
    settings = get_settings()
    log(
        "INFO",
        "-",
        "-",
        str(uuid4()),
        "Agent Harness initialized",
        context={"app_name": settings.app_name},
    )
    provider = create_provider(settings)


if __name__ == "__main__":
    main()