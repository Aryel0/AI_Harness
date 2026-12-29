import argparse
import asyncio
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config.settings import get_settings
from src.model.factory import create_provider
from src.schemas.messages import Message, MessageType


async def run_prompt(prompt: str) -> str:
    provider = create_provider(get_settings())
    response = await provider.complete(
        [Message(type=MessageType.USER, content=prompt)],
        [],
    )
    return response.content or ""


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Send one prompt to the configured model provider."
    )
    parser.add_argument("prompt", help="The prompt to send")
    args = parser.parse_args()

    print(asyncio.run(run_prompt(args.prompt)))


if __name__ == "__main__":
    main()
