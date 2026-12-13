import asyncio
import os

import ignis
from ignis import utils, widgets
from ignis.css_manager import CssInfoString, CssManager
from ignis_mpris import PlaybackStatus, Player
from jinja2 import Template

from services.material import MaterialService
from setup import get_mpris_service

mpris = get_mpris_service()
css_manager = CssManager.get_default()
material = MaterialService.get_default()

MEDIA_TEMPLATE = utils.get_current_dir() + "/media.scss"
MEDIA_SCSS_CACHE_DIR = ignis.CACHE_DIR + "/media"  # type: ignore
MEDIA_ART_FALLBACK = utils.get_current_dir() + "/../../../misc/media-art-fallback.png"
os.makedirs(MEDIA_SCSS_CACHE_DIR, exist_ok=True)


PLAYER_ICONS = {
    "spotify": "spotify-symbolic",
    "firefox": "firefox-browser-symbolic",
    "chrome": "chrome-symbolic",
    None: "folder-music-symbolic",
}


def get_playback_icon(status: PlaybackStatus) -> str:

    if status == PlaybackStatus.Playing:
        return "media-playback-pause-symbolic"
    else:
        return "media-playback-start-symbolic"


class Player(widgets.Revealer):
    def __init__(self, player: Player) -> None:
        self._player = player
        self._colors_path = f"{MEDIA_SCSS_CACHE_DIR}/{self.clean_desktop_entry()}.scss"
        player.connect_removed(lambda: self.destroy())
        player.connect_cached_cover_art(lambda _: self.load_colors())
        self.load_colors()

        super().__init__(
            transition_type="slide_down",
            reveal_child=False,
            css_classes=[self.get_css("media")],
            child=widgets.Overlay(
                child=widgets.Box(css_classes=[self.get_css("media-image")]),
                overlays=[
                    widgets.Box(
                        hexpand=True,
                        vexpand=True,
                        css_classes=[self.get_css("media-image-gradient")],
                    ),
                    widgets.Icon(
                        icon_name=self.get_player_icon(),
                        pixel_size=22,
                        halign="start",
                        valign="start",
                        css_classes=[self.get_css("media-player-icon")],
                    ),
                    widgets.Box(
                        vertical=True,
                        hexpand=True,
                        css_classes=[self.get_css("media-content")],
                        child=[
                            widgets.Box(
                                vexpand=True,
                                valign="center",
                                child=[
                                    widgets.Box(
                                        hexpand=True,
                                        vertical=True,
                                        child=[
                                            widgets.Label(
                                                ellipsize="end",
                                                label=player.bind_metadata(
                                                    lambda x: x.title
                                                ),
                                                max_width_chars=30,
                                                halign="start",
                                                css_classes=[
                                                    self.get_css("media-title")
                                                ],
                                            ),
                                            widgets.Label(
                                                label=player.bind_metadata(
                                                    lambda x: x.artist
                                                ),
                                                max_width_chars=30,
                                                ellipsize="end",
                                                halign="start",
                                                css_classes=[
                                                    self.get_css("media-artist")
                                                ],
                                            ),
                                        ],
                                    ),
                                    widgets.Button(
                                        child=widgets.Icon(
                                            image=player.bind_playback_status(
                                                lambda x: get_playback_icon(x)
                                            ),
                                            pixel_size=18,
                                        ),
                                        on_click=lambda x: asyncio.create_task(
                                            player.play_pause()
                                        ),
                                        visible=player.can_play,
                                        css_classes=player.bind_playback_status(
                                            lambda value: (
                                                [
                                                    self.get_css(
                                                        "media-playback-button"
                                                    ),
                                                    "playing",
                                                ]
                                                if value == PlaybackStatus.Playing
                                                else [
                                                    self.get_css(
                                                        "media-playback-button"
                                                    ),
                                                    "paused",
                                                ]
                                            ),
                                        ),
                                    ),
                                ],
                            ),
                        ],
                    ),
                    widgets.Box(
                        vexpand=True,
                        valign="end",
                        style="padding: 1rem;",
                        child=[
                            widgets.Scale(
                                value=player.bind_position(),
                                max=player.bind_metadata(lambda x: x.length or 1),
                                hexpand=True,
                                css_classes=[self.get_css("media-scale")],
                                on_change=lambda x: asyncio.create_task(
                                    self._player.set_position_async(x.value)
                                ),
                                visible=player.bind_position(lambda value: value != -1),
                            ),
                            widgets.Button(
                                child=widgets.Icon(
                                    image="media-skip-backward-symbolic",
                                    pixel_size=20,
                                ),
                                css_classes=[self.get_css("media-skip-button")],
                                on_click=lambda x: asyncio.create_task(
                                    player.previous_async()
                                ),
                                visible=player.bind_can_go_previous(),
                                style="margin-left: 1rem;",
                            ),
                            widgets.Button(
                                child=widgets.Icon(
                                    image="media-skip-forward-symbolic",
                                    pixel_size=20,
                                ),
                                css_classes=[self.get_css("media-skip-button")],
                                on_click=lambda x: asyncio.create_task(
                                    player.next_async()
                                ),
                                visible=player.bind_can_go_next(),
                                style="margin-left: 1rem;",
                            ),
                        ],
                    ),
                ],
            ),
        )

    def get_player_icon(self) -> str:
        if self._player.desktop_entry == "firefox":
            return PLAYER_ICONS["firefox"]
        elif self._player.desktop_entry == "spotify":
            return PLAYER_ICONS["spotify"]
        elif self._player.metadata.track_id is not None:
            if (
                "chromium" in self._player.metadata.track_id
                or "chrome" in self._player.metadata.track_id
            ):
                return PLAYER_ICONS["chrome"]

        return PLAYER_ICONS[None]

    def destroy(self) -> None:
        self.set_reveal_child(False)
        utils.Timeout(self.transition_duration, super().unparent)

    def get_css(self, class_name: str) -> str:
        return f"{class_name}-{self.clean_desktop_entry()}"

    def load_colors(self) -> None:
        if not self._player.cached_cover_art:
            art_url = MEDIA_ART_FALLBACK
        else:
            art_url = self._player.cached_cover_art

        colors = material.get_colors_from_img(art_url, True)
        colors["art_url"] = art_url
        colors["desktop_entry"] = self.clean_desktop_entry()

        with open(MEDIA_TEMPLATE) as file:
            template_rendered = Template(file.read()).render(colors)

        if self._player.desktop_entry in css_manager.list_css_info_names():
            css_manager.remove_css(self._player.desktop_entry)

        css_manager.apply_css(
            CssInfoString(
                name=self._player.desktop_entry,
                compiler_function=lambda string: utils.sass_compile(string=string),
                string=template_rendered,
            )
        )

    def clean_desktop_entry(self) -> str:
        return self._player.desktop_entry.replace(".", "-")


class Media(widgets.Box):
    def __init__(self):
        super().__init__(
            vertical=True,
            setup=lambda self: mpris.connect_player_added(
                lambda player: self.__add_player(player)
            ),
            css_classes=["rec-unset"],
        )

    def __add_player(self, obj: Player) -> None:
        print(obj)
        player = Player(obj)
        self.append(player)
        player.set_reveal_child(True)
