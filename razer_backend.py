from __future__ import annotations

import logging
import shutil
import socket
import subprocess
import time
from typing import Any, Optional, Sequence

# =====================================================================
# [SECTION 1] LOGGING, CONSTANTS & OPTIONAL HARDWARE SDK IMPORTS
# =====================================================================
logger = logging.getLogger("openchroma.backend")

DEFAULT_KEYPAD_RGB: tuple[int, int, int] = (0, 255, 102)
DEFAULT_LOGO_RGB: tuple[int, int, int] = (0, 255, 102)
DEFAULT_SCROLL_RGB: tuple[int, int, int] = (0, 255, 102)
DEFAULT_MOUSEMAT_RGB: tuple[int, int, int] = (0, 255, 102)

try:
    from openrazer.client import DeviceManager as RazerDeviceManager
except Exception:
    RazerDeviceManager = None

try:
    from openrgb import OpenRGBClient
    from openrgb.utils import RGBColor
except Exception:
    OpenRGBClient = None
    RGBColor = None


# =====================================================================
# [SECTION 2] OPENRGB DEVICE HELPERS (MOUSE ZONES & FALLBACK ONLY)
# =====================================================================
def resolve_openrgb_mousemat(client: Any) -> Any:
    """Finds a mousemat/mousepad device in an OpenRGB client if present."""
    if client is None:
        return None
    devices = getattr(client, "devices", None) or []
    for dev in devices:
        name = (getattr(dev, "name", "") or "").lower()
        dev_type = str(getattr(dev, "type", "") or "").lower()
        if any(
            token in name
            for token in (
                "mousemat",
                "mouse mat",
                "mousepad",
                "mouse pad",
                "firefly",
                "goliathus",
            )
        ):
            return dev
        if any(token in dev_type for token in ("mousemat", "mousepad")):
            return dev
    return None


class RazerBackend:
    """Hardware backend: OpenRazer first for mouse/keyboard/mousemat, OpenRGB for mouse zones."""

    # =================================================================
    # [SECTION 3] STATE INITIALIZATION, DEVICE ENUMERATION & DETECTION
    # =================================================================
    software_dim = {"mouse"}

    def __init__(self, auto_openrgb: bool = False):
        self.auto_openrgb = auto_openrgb
        self.error: Optional[str] = None
        self.devices: dict[str, Any] = {
            "keyboard": None,
            "mouse": None,
            "mousemat": None,
        }
        self._color: dict[str, tuple[int, int, int]] = {
            "keyboard": DEFAULT_KEYPAD_RGB,
            "mouse": DEFAULT_KEYPAD_RGB,
            "mousemat": DEFAULT_MOUSEMAT_RGB,
        }
        self._level: dict[str, int] = {
            "keyboard": 100,
            "mouse": 100,
            "mousemat": 100,
        }
        self._poll_rate: dict[str, int] = {
            "keyboard": 1000,
            "mouse": 1000,
        }
        self._mouse_zones: Optional[tuple[Any, ...]] = None
        self._rgb_client: Any = None
        self._rgb_tried: bool = False
        self._manager: Any = None
        self.refresh_devices()

    @staticmethod
    def _resolve_kind(kind: str) -> str:
        k = (kind or "").strip().lower()
        if k in ("mousepad", "mouse_pad", "mouse-pad", "mat", "firefly"):
            return "mousemat"
        if k in ("kb", "keys"):
            return "keyboard"
        return k

    @staticmethod
    def _clamp_rgb(rgb: Sequence[int]) -> tuple[int, int, int]:
        return (
            max(0, min(255, int(rgb[0]))),
            max(0, min(255, int(rgb[1]))),
            max(0, min(255, int(rgb[2]))),
        )

    def _mousemat_device(self) -> Any:
        return self.devices.get("mousemat")

    @staticmethod
    def _has_openrazer_matrix(dev: Any) -> bool:
        return bool(
            dev is not None
            and hasattr(dev, "fx")
            and hasattr(dev.fx, "advanced")
            and hasattr(dev.fx.advanced, "matrix")
            and hasattr(dev.fx.advanced, "draw")
        )

    def get_matrix_dimensions(self, kind: str) -> tuple[int, int] | None:
        """Returns (rows, cols) for an OpenRazer matrix device, or None if unavailable."""
        resolved = self._resolve_kind(kind)
        dev = self.devices.get(resolved)
        if not self._has_openrazer_matrix(dev):
            return None
        try:
            rows = int(getattr(dev.fx.advanced, "rows", 0) or 0)
            cols = int(getattr(dev.fx.advanced, "cols", 0) or 0)
            if rows > 0 and cols > 0:
                return (rows, cols)
        except Exception:
            pass
        return None

    def get_device_info(self, kind: str) -> dict[str, Any]:
        """Returns capabilities and matrix/LED dimensions for a device role."""
        resolved = self._resolve_kind(kind)
        dev = self.devices.get(resolved)
        dims = self.get_matrix_dimensions(resolved)
        info: dict[str, Any] = {
            "kind": resolved,
            "present": self.has(resolved),
            "name": self.name(resolved),
            "has_matrix": dims is not None,
            "has_static": self.has(resolved, "lighting_static"),
            "has_brightness": self.has(resolved, "brightness"),
            "has_dpi": self.has(resolved, "dpi") if resolved == "mouse" else False,
            "has_poll_rate": self.has(resolved, "poll_rate"),
            "rows": dims[0] if dims is not None else None,
            "cols": dims[1] if dims is not None else None,
        }
        return info

    def name(self, kind: str) -> str:
        """Returns the human-readable device name for a device kind ('keyboard', 'mouse', 'mousemat')."""
        resolved = self._resolve_kind(kind)
        dev = self.devices.get(resolved)
        if dev is not None:
            dev_name = getattr(dev, "name", None)
            if dev_name:
                return str(dev_name)

        client = self._ensure_rgb_client()
        if client is not None:
            if resolved == "mousemat":
                pad = resolve_openrgb_mousemat(client)
                if pad is not None and getattr(pad, "name", None):
                    return str(pad.name)
            elif resolved == "mouse":
                for d in getattr(client, "devices", None) or []:
                    dname = str(getattr(d, "name", "") or "")
                    dtype = str(getattr(d, "type", "") or "").lower()
                    if "mouse" in dtype or any(
                        tok in dname.lower()
                        for tok in ("naga", "mouse", "deathadder", "basilisk", "viper")
                    ):
                        if dname:
                            return dname

        return "None" if dev is None else "Razer Device"

    def is_mmo_mouse(self) -> bool:
        """Returns True if a multi-button / MMO mouse (such as a Razer Naga) is detected."""
        mdev = self.devices.get("mouse")
        if mdev is not None:
            mname = str(getattr(mdev, "name", "") or "").lower()
            if any(tok in mname for tok in ("naga", "mmo", "trinity")):
                return True
            cols = (
                getattr(getattr(getattr(mdev, "fx", None), "advanced", None), "cols", 0)
                or 0
            )
            if int(cols) >= 7:
                return True

        client = self._ensure_rgb_client()
        if client is not None:
            for d in getattr(client, "devices", None) or []:
                dname = str(getattr(d, "name", "") or "").lower()
                if any(tok in dname for tok in ("naga", "mmo", "trinity")):
                    return True

        return False

    def supported_poll_rates(self, kind: str = "mouse") -> list[int]:
        """Returns supported polling rates in Hz for a device ('mouse' or 'keyboard')."""
        resolved = self._resolve_kind(kind)
        dev = self.devices.get(resolved)
        if dev is not None:
            for attr in ("supported_poll_rates", "poll_rates"):
                try:
                    val = getattr(dev, attr, None)
                except (NotImplementedError, Exception):
                    continue
                if callable(val):
                    try:
                        rates = [int(x) for x in val() if int(x) > 0]
                        if rates:
                            return sorted(set(rates))
                    except (NotImplementedError, Exception):
                        pass
                elif isinstance(val, (list, tuple, set)):
                    rates = [int(x) for x in val if int(x) > 0]
                    if rates:
                        return sorted(set(rates))

        if resolved in ("mouse", "keyboard"):
            return [125, 500, 1000]
        return []

    def get_poll_rate(self, kind: str = "mouse") -> int:
        """Returns the current polling rate in Hz for a device ('mouse' or 'keyboard')."""
        resolved = self._resolve_kind(kind)
        dev = self.devices.get(resolved)
        if dev is not None:
            for attr in ("poll_rate", "dpi_poll_rate"):
                try:
                    val = getattr(dev, attr, None)
                    if callable(val):
                        val = val()
                    rate = int(val)
                    if rate > 0:
                        self._poll_rate[resolved] = rate
                        return rate
                except (NotImplementedError, TypeError, ValueError, Exception):
                    continue
        return self._poll_rate.get(resolved, 1000)

    def set_poll_rate(self, rate_hz: int, kind: str = "mouse") -> bool:
        """Sets the polling rate in Hz for a device ('mouse' or 'keyboard')."""
        resolved = self._resolve_kind(kind)
        rate = int(rate_hz)
        self._poll_rate[resolved] = rate
        dev = self.devices.get(resolved)
        if dev is None:
            return False
        try:
            if hasattr(dev, "poll_rate"):
                dev.poll_rate = rate
                return True
        except (NotImplementedError, Exception) as e:
            logger.debug("set_poll_rate(%s, %s) handled: %s", resolved, rate, e)
        return False

    def get_dpi(self) -> tuple[int, int]:
        """Returns the current (dpi_x, dpi_y) for the detected mouse."""
        mdev = self.devices.get("mouse")
        if mdev is not None:
            for attr in ("dpi", "dpi_xy"):
                try:
                    val = getattr(mdev, attr, None)
                    if callable(val):
                        val = val()
                    if isinstance(val, (tuple, list)) and len(val) >= 2:
                        return (int(val[0]), int(val[1]))
                    if isinstance(val, (int, float)) and int(val) > 0:
                        d = int(val)
                        return (d, d)
                except (NotImplementedError, TypeError, ValueError, Exception):
                    continue
        return (800, 800)

    def set_dpi(self, dpi_x: int, dpi_y: Optional[int] = None) -> bool:
        """Sets mouse DPI (X and optional Y) via OpenRazer if supported."""
        dx = max(100, int(dpi_x))
        dy = max(100, int(dpi_y if dpi_y is not None else dpi_x))
        mdev = self.devices.get("mouse")
        if mdev is None:
            return False
        try:
            if hasattr(mdev, "dpi"):
                mdev.dpi = (dx, dy)
                return True
        except (NotImplementedError, TypeError, Exception):
            pass
        try:
            if hasattr(mdev, "set_dpi") and callable(mdev.set_dpi):
                mdev.set_dpi(dx, dy)
                return True
        except (NotImplementedError, TypeError, Exception) as e:
            logger.debug("set_dpi(%s, %s) handled: %s", dx, dy, e)
        return False

    def refresh_devices(self) -> None:
        self.error = None
        self.devices = {
            "keyboard": None,
            "mouse": None,
            "mousemat": None,
        }
        if RazerDeviceManager is None:
            return
        try:
            self._manager = RazerDeviceManager()
            devs = getattr(self._manager, "devices", []) or []
            for dev in devs:
                dtype = str(getattr(dev, "type", "") or "").lower()
                name = str(getattr(dev, "name", "") or "").lower()

                if dtype == "keyboard" or (
                    not dtype
                    and any(tok in name for tok in ("keyboard", "ornata", "huntsman", "blackwidow", "cynosa", "tartarus"))
                ):
                    if self.devices["keyboard"] is None:
                        self.devices["keyboard"] = dev
                elif dtype in ("mousemat", "mousepad") or (
                    not dtype
                    and any(tok in name for tok in ("mousemat", "mousepad", "firefly", "goliathus", "strider"))
                ):
                    if self.devices["mousemat"] is None:
                        self.devices["mousemat"] = dev
                elif dtype == "mouse" or (
                    not dtype
                    and any(tok in name for tok in ("mouse", "naga", "deathadder", "basilisk", "viper", "cobra", "mamba"))
                ):
                    if self.devices["mouse"] is None:
                        self.devices["mouse"] = dev
        except Exception as e:
            self.error = str(e)
            logger.warning("Failed to enumerate OpenRazer devices: %s", e)

    # =================================================================
    # [SECTION 4] OPENRGB CLIENT & COMMIT HELPERS
    # =================================================================
    @staticmethod
    def _port_open(
        host: str = "127.0.0.1", port: int = 6742, timeout: float = 0.15
    ) -> bool:
        try:
            with socket.create_connection((host, port), timeout=timeout):
                return True
        except OSError:
            return False

    def _ensure_rgb_client(self, force_start: bool = False) -> Any:
        if OpenRGBClient is None:
            return None
        if self._rgb_client is not None:
            return self._rgb_client

        if not self._port_open():
            if not (force_start or self.auto_openrgb):
                return None
            if self._rgb_tried:
                return None
            self._rgb_tried = True
            try:
                if shutil.which("openrgb"):
                    subprocess.Popen(
                        ["openrgb", "--server", "--startminimized"],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                    )
                elif shutil.which("flatpak"):
                    subprocess.Popen(
                        [
                            "flatpak",
                            "run",
                            "org.openrgb.OpenRGB",
                            "--server",
                            "--startminimized",
                        ],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                    )
                for _ in range(50):
                    if self._port_open():
                        break
                    time.sleep(0.1)
            except Exception as e:
                logger.warning("OpenRGB connection failed: %s", e)
                return None

        if not self._port_open():
            return None

        try:
            client = OpenRGBClient.__new__(OpenRGBClient)
            client.plugins = []
            OpenRGBClient.update_plugins = lambda self: None
            OpenRGBClient.__init__(client, "127.0.0.1", 6742, name="OpenChroma")
            self._rgb_client = client
            return self._rgb_client
        except Exception as e:
            logger.debug("OpenRGB connection failed: %s", e)
            return None

    def stop_rgb_server(self) -> None:
        """Releases any active OpenRGB client connection cleanly."""
        client = self._rgb_client
        self._rgb_client = None
        self._rgb_tried = False
        if client is not None:
            for attr in ("disconnect", "close"):
                fn = getattr(client, attr, None)
                if callable(fn):
                    try:
                        fn()
                        break
                    except Exception:
                        pass

    @staticmethod
    def _select_rgb_mouse_mode(dev: Any) -> None:
        modes = getattr(dev, "modes", None) or []
        for idx, m in enumerate(modes):
            mname = (getattr(m, "name", "") or "").lower()
            if mname in ("direct", "custom", "static"):
                try:
                    dev.set_mode(idx)
                except Exception:
                    pass
                break

    @staticmethod
    def _commit_rgb_device(dev: Any) -> None:
        for method_name in ("update", "show"):
            fn = getattr(dev, method_name, None)
            if callable(fn):
                try:
                    fn()
                    return
                except Exception:
                    pass

    # =================================================================
    # [SECTION 5] OPENRAZER-FIRST MOUSEMAT & KEYBOARD MATRIX WRITERS
    # =================================================================
    def set_matrix_effect_custom(self, kind: str = "keyboard") -> bool:
        """Prepares an OpenRazer device for custom matrix drawing if supported."""
        resolved = self._resolve_kind(kind)
        dev = self.devices.get(resolved)
        if not self._has_openrazer_matrix(dev):
            return False
        return True

    def set_matrix_custom_frame(
        self, kind: str, frame: Sequence[Sequence[tuple[int, int, int]]]
    ) -> bool:
        """Writes a 2D RGB matrix frame to an OpenRazer device bounded by its detected matrix size."""
        resolved = self._resolve_kind(kind)
        dev = self.devices.get(resolved)
        if not self._has_openrazer_matrix(dev) or not frame:
            return False

        try:
            adv = dev.fx.advanced
            dims = self.get_matrix_dimensions(resolved)
            max_rows = dims[0] if dims is not None else len(frame)
            max_cols = dims[1] if dims is not None else len(frame[0])
            scale = (
                self._level.get(resolved, 100) / 100.0
                if resolved in self.software_dim
                else 1.0
            )

            for r_idx in range(min(max_rows, len(frame))):
                row = frame[r_idx]
                for c_idx in range(min(max_cols, len(row))):
                    r, g, b = self._clamp_rgb(row[c_idx])
                    if resolved in self.software_dim:
                        r = int(round(r * scale))
                        g = int(round(g * scale))
                        b = int(round(b * scale))
                    adv.matrix[r_idx, c_idx] = (r, g, b)

            adv.draw()
            return True
        except Exception as e:
            logger.warning("set_matrix_custom_frame(%s) failed: %s", resolved, e)
            return False

    def _write_openrazer_mousemat_static(
        self, dev: Any, r: int, g: int, b: int
    ) -> bool:
        """Applies a solid color to an OpenRazer mousemat via matrix or static FX."""
        rgb = self._clamp_rgb((r, g, b))
        if self._has_openrazer_matrix(dev):
            try:
                adv = dev.fx.advanced
                dims = self.get_matrix_dimensions("mousemat")
                cols = dims[1] if dims is not None else max(1, int(getattr(adv, "cols", 19) or 19))
                for idx in range(cols):
                    adv.matrix[0, idx] = rgb
                adv.draw()
                return True
            except Exception as e:
                logger.warning("OpenRazer mousemat matrix static flush failed: %s", e)

        try:
            if (
                self.has("mousemat", "lighting_static")
                and hasattr(dev, "fx")
                and hasattr(dev.fx, "static")
            ):
                dev.fx.static(*rgb)
                if (
                    self.has("mousemat", "lighting_logo_static")
                    and hasattr(dev, "fx")
                    and hasattr(dev.fx, "misc")
                ):
                    dev.fx.misc.logo.static(*rgb)
                if (
                    self.has("mousemat", "lighting_scroll_static")
                    and hasattr(dev, "fx")
                    and hasattr(dev.fx, "misc")
                ):
                    dev.fx.misc.scroll_wheel.static(*rgb)
                return True
        except Exception as e:
            logger.debug("OpenRazer mousemat fx.static path handled: %s", e)

        return False

    def set_mousemat_leds(self, leds: list[tuple[int, int, int]]) -> bool:
        """Pushes an LED array to the mousemat through OpenRazer first, with OpenRGB fallback."""
        if not leds:
            return False

        dev = self._mousemat_device()
        if dev is not None:
            if self._has_openrazer_matrix(dev):
                try:
                    adv = dev.fx.advanced
                    dims = self.get_matrix_dimensions("mousemat")
                    cols = dims[1] if dims is not None else max(1, int(getattr(adv, "cols", len(leds)) or len(leds)))
                    for idx in range(cols):
                        adv.matrix[0, idx] = self._clamp_rgb(leds[idx % len(leds)])
                    adv.draw()
                    return True
                except Exception as e:
                    logger.warning("OpenRazer mousemat matrix flush failed: %s", e)
                    return False

            r, g, b = leds[0]
            return self._write_openrazer_mousemat_static(dev, r, g, b)

        client = self._ensure_rgb_client()
        if client is not None and RGBColor is not None:
            try:
                pad = resolve_openrgb_mousemat(client)
                if pad is not None:
                    self._select_rgb_mouse_mode(pad)
                    led_count = len(getattr(pad, "leds", []) or [])
                    if led_count > 0:
                        mapped = [
                            RGBColor(*self._clamp_rgb(leds[i % len(leds)]))
                            for i in range(led_count)
                        ]
                        pad.set_colors(mapped)
                        self._commit_rgb_device(pad)
                        return True
            except Exception as e:
                logger.warning("OpenRGB mousemat fallback failed: %s", e)

        return False

    # =================================================================
    # [SECTION 6] CAPABILITY QUERIES, STATIC COLOR, BRIGHTNESS & OFF
    # =================================================================
    def has(self, kind: str, capability: Optional[str] = None) -> bool:
        resolved = self._resolve_kind(kind)
        dev = self.devices.get(resolved)

        if capability is None:
            if dev is not None:
                return True
            if resolved == "mousemat":
                client = self._ensure_rgb_client()
                return bool(client and resolve_openrgb_mousemat(client) is not None)
            return False

        try:
            if dev is not None and dev.has(capability):
                return True
            if resolved == "mousemat" and capability == "lighting_static":
                return self._has_openrazer_matrix(dev)
            return False
        except Exception:
            return False

    def set_static(self, kind: str, r: int, g: int, b: int) -> bool:
        resolved = self._resolve_kind(kind)
        dev = self.devices.get(resolved)

        if resolved == "mousemat":
            if dev is None:
                return False
            self._color["mousemat"] = (int(r), int(g), int(b))
            scale = self._level.get("mousemat", 100) / 100.0
            sr = max(0, min(255, int(round(int(r) * scale))))
            sg = max(0, min(255, int(round(int(g) * scale))))
            sb = max(0, min(255, int(round(int(b) * scale))))
            return self._write_openrazer_mousemat_static(dev, sr, sg, sb)

        if not dev or not self.has(resolved, "lighting_static"):
            return False
        self._color[resolved] = (r, g, b)
        if resolved == "mouse":
            self._mouse_zones = None
            r, g, b = self._scale_mouse_rgb((r, g, b))
        try:
            dev.fx.static(r, g, b)
            if self.has(resolved, "lighting_logo_static"):
                dev.fx.misc.logo.static(r, g, b)
            if self.has(resolved, "lighting_scroll_static"):
                dev.fx.misc.scroll_wheel.static(r, g, b)
            return True
        except Exception as e:
            logger.warning("set_static(%s) failed: %s", resolved, e)
            return False

    def set_brightness(self, kind: str, percent: int) -> bool:
        resolved = self._resolve_kind(kind)
        dev = self.devices.get(resolved)
        level = max(0, min(100, int(percent)))
        self._level[resolved] = level

        if resolved == "mousemat":
            if dev is None:
                return False
            try:
                if self.has("mousemat", "brightness"):
                    dev.brightness = level
                r, g, b = self._color.get("mousemat", DEFAULT_MOUSEMAT_RGB)
                sr = max(0, min(255, int(round(r * (level / 100.0)))))
                sg = max(0, min(255, int(round(g * (level / 100.0)))))
                sb = max(0, min(255, int(round(b * (level / 100.0)))))
                return self._write_openrazer_mousemat_static(dev, sr, sg, sb)
            except Exception as e:
                logger.warning("set_brightness(mousemat) failed: %s", e)
                return False

        if not dev or not self.has(resolved, "brightness"):
            return False
        try:
            if resolved in self.software_dim:
                if self._mouse_zones is not None:
                    return self.set_mouse_zones(*self._mouse_zones)
                return self.set_static(resolved, *self._color[resolved])
            dev.brightness = level
            return True
        except Exception as e:
            logger.warning("set_brightness(%s) failed: %s", resolved, e)
            return False

    def set_none(self, kind: str) -> bool:
        resolved = self._resolve_kind(kind)
        dev = self.devices.get(resolved)
        if resolved == "mousemat":
            if dev is None:
                return False
            try:
                if hasattr(dev, "fx") and hasattr(dev.fx, "none"):
                    dev.fx.none()
                    return True
            except Exception:
                pass
            return self._write_openrazer_mousemat_static(dev, 0, 0, 0)

        if not dev:
            return False
        try:
            dev.fx.none()
            return True
        except Exception as e:
            logger.warning("set_none(%s) failed: %s", resolved, e)
            return False

    # =================================================================
    # [SECTION 7] OPENRGB PER-ZONE MOUSE CONTROLS
    # =================================================================
    def _scale_mouse_rgb(self, rgb: tuple[int, int, int]) -> tuple[int, int, int]:
        scale = self._level.get("mouse", 100) / 100.0
        return (
            max(0, min(255, int(round(rgb[0] * scale)))),
            max(0, min(255, int(round(rgb[1] * scale)))),
            max(0, min(255, int(round(rgb[2] * scale)))),
        )

    def paint_mouse_zones(
        self,
        scroll: Optional[tuple[int, int, int]] = None,
        logo: Optional[tuple[int, int, int]] = None,
        keypad: Optional[tuple[int, int, int]] = None,
    ) -> bool:
        """Paints mouse zones using explicit RGB tuples or defaults."""
        s_rgb = self._clamp_rgb(scroll) if scroll is not None else DEFAULT_SCROLL_RGB
        l_rgb = self._clamp_rgb(logo) if logo is not None else DEFAULT_LOGO_RGB
        k_rgb = self._clamp_rgb(keypad) if keypad is not None else DEFAULT_KEYPAD_RGB
        return self.set_mouse_zones(s_rgb, l_rgb, k_rgb)

    def set_mouse_zones(
        self,
        scroll: tuple[int, int, int],
        logo: tuple[int, int, int],
        left: tuple[int, int, int],
        right: Optional[tuple[int, int, int]] = None,
    ) -> bool:
        """Applies per-zone colors to the mouse via OpenRGB without touching the mousemat."""
        r_rgb = right if right is not None else left
        self._mouse_zones = (scroll, logo, left, r_rgb)
        client = self._ensure_rgb_client(force_start=True)
        if client is None or RGBColor is None:
            logger.warning("set_mouse_zones: client=%s RGBColor=%s", client, RGBColor)
            return False
        try:
            devices = getattr(client, "devices", None) or []
            mouse_dev = None
            for d in devices:
                dname = (getattr(d, "name", "") or "").lower()
                dtype = str(getattr(d, "type", "") or "").lower()
                if "mouse" in dtype or any(
                    tok in dname
                    for tok in ("naga", "mouse", "deathadder", "basilisk", "viper")
                ):
                    mouse_dev = d
                    break
            if mouse_dev is None:
                logger.warning("set_mouse_zones: no mouse found in %s", [getattr(d, 'name', '?') for d in devices])
                return False

            self._select_rgb_mouse_mode(mouse_dev)
            leds = getattr(mouse_dev, "leds", None) or []
            if not leds:
                return False

            c_scroll = RGBColor(*self._scale_mouse_rgb(scroll))
            c_logo = RGBColor(*self._scale_mouse_rgb(logo))
            c_left = RGBColor(*self._scale_mouse_rgb(left))
            c_right = RGBColor(*self._scale_mouse_rgb(r_rgb))

            colors: list[Any] = []
            for idx, led in enumerate(leds):
                lname = (getattr(led, "name", "") or "").lower()
                if "scroll" in lname or "wheel" in lname:
                    colors.append(c_scroll)
                elif "logo" in lname:
                    colors.append(c_logo)
                elif "right" in lname:
                    colors.append(c_right)
                elif "left" in lname or "side" in lname or "naga" in lname:
                    colors.append(c_left)
                else:
                    colors.append([c_scroll, c_logo, c_left, c_right][idx % 4])

            mouse_dev.set_colors(colors)
            self._commit_rgb_device(mouse_dev)
            return True
        except Exception as err:
            logger.warning("set_mouse_zones failed (%s): %r", type(err).__name__, err)
            self._rgb_client = None
            return False