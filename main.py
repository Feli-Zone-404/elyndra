"""ELYNDRA entry point (desktop + Pygbag web)."""
import asyncio
import pygame  # pygbag needs this import here
from core.game import Game

async def main():
    await Game().run()

asyncio.run(main())
