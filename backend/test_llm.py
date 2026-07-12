import asyncio
import os
import sys

from llm.client import LLMClient
from config.settings import get_settings

async def main():
    settings = get_settings()
    c = LLMClient(settings.llm)
    c.initialize()
    print('Model:', c._settings.model)
    res = await c.check_health()
    print('Result:', res)

if __name__ == '__main__':
    asyncio.run(main())
