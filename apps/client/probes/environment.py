"""Describe the device for the report, without names that identify its owner."""

import platform

import flet as ft

from trasa_core.diagnostics import Environment

_FIRST_WINDOWS_11_BUILD = 22_000


async def read_environment(page: ft.Page) -> Environment:
    """Ask the running application for its version and the device it runs on."""
    package = await page.get_package_info()
    device, system = describe_device(await page.get_device_info())
    return Environment(
        device=device,
        system=system,
        app_version=package.version,
        build=package.build_number,
        python_version=platform.python_version(),
        flet_version=ft.__version__,
    )


def describe_device(info: ft.DeviceInfo | None) -> tuple[str, str]:
    """Return the device and the system. The computer name is left out: it can be personal."""
    match info:
        case ft.AndroidDeviceInfo():
            system = f"Android {info.version.release} (SDK {info.version.sdk})"
            return f"{info.manufacturer} {info.model}", system
        case ft.WindowsDeviceInfo():
            # Windows 11 still introduces itself as Windows 10, only the build number differs.
            name = 11 if info.build_number >= _FIRST_WINDOWS_11_BUILD else 10
            return "Komputer", f"Windows {name} {info.display_version} ({info.build_number})"
        case _:
            return "Komputer", f"{platform.system()} {platform.release()}"
