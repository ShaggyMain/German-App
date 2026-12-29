"""Entry point of Trasa on Android and Windows."""

import flet as ft

from screens.diagnostics import DiagnosticsScreen


async def main(page: ft.Page) -> None:
    """Open the only screen of stage 1."""
    await DiagnosticsScreen(page).open()


if __name__ == "__main__":
    ft.run(main)
