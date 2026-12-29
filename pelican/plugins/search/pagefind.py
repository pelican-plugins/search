"""Generate a search index using Pagefind."""

import logging
from pathlib import Path
from shutil import which
import subprocess

import rtoml

from .base import SearchGenerator

try:
    from pagefind.service import get_executable
except ImportError:
    get_executable = None

logger = logging.getLogger(__name__)

# Characters with a special meaning in Pagefind's glob patterns
GLOB_CHARACTERS = frozenset("?*$:<>()[]{},\\")


class PagefindGenerator(SearchGenerator):
    """Generate Pagefind settings and use them to build the search index."""

    def __init__(self, context, settings, path, theme, output_path, *null):
        super().__init__(context, settings, path, theme, output_path, *null)
        # Copy the options so that the user's settings are not modified
        self.options = dict(settings.get("PAGEFIND_OPTIONS", {}))
        if self.options.get("serve"):
            raise ValueError(
                "The Pagefind `serve` option is not supported, "
                "since it would prevent Pelican from finishing. "
                "Use `pelican --listen` instead."
            )

    def generate_output(self, writer):
        # By default, Pagefind indexes every HTML file in the output directory,
        # including drafts, so tell it exactly which files should be indexed.
        if "glob" not in self.options:
            files = self.get_input_files()
            if not files:
                logger.warning("Search plugin found no content to index.")
                return
            self.options["glob"] = self.build_glob(files)
        self.options.setdefault("site", ".")

        self.generate_pagefind_settings(Path(self.output_path) / "pagefind.toml")
        self.build_search_index()

    def generate_pagefind_settings(self, settings_path: Path):
        with settings_path.open("w", encoding="utf-8") as fd:
            rtoml.dump(obj=self.options, file=fd)

    def build_search_index(self):
        try:
            # Pagefind reads its settings file from the current working directory
            output = subprocess.run(
                [self.get_pagefind_path()],
                cwd=self.output_path,
                capture_output=True,
                encoding="utf-8",
                check=True,
            )
        except subprocess.CalledProcessError as e:
            raise Exception(f"Search plugin reported {e.stdout}{e.stderr}") from e

        logger.debug("Search plugin reported %s", output.stdout)
        if output.stderr:
            logger.warning("Search plugin reported %s", output.stderr)

    def get_pagefind_path(self) -> str:
        """Find Pagefind via its Python package or, failing that, on $PATH."""
        executable = (
            get_executable()
            if get_executable
            else which("pagefind_extended") or which("pagefind")
        )
        if not executable:
            raise Exception(
                "Pagefind must be installed, either via "
                "`python -m pip install 'pelican-search[pagefind]'` "
                "or by making it available on $PATH."
            )
        return str(Path(executable).resolve())

    def get_input_files(self) -> list[str]:
        """Return the paths to index, relative to the output directory."""
        files = [page.save_as for page in self.get_pages()]

        # `get_pages` omits page translations, to preserve what is probably a bug in
        # the original Stork generator. Until/unless we decide to fix that,
        # page translations are added here instead.
        files += [
            translation.save_as
            for page in self.context["pages"]
            for translation in page.translations
        ]

        # Template pages can be any type of file, but Pagefind only reads HTML
        files += [
            save_as
            for save_as in self.tpages.values()
            if Path(save_as).suffix in {".html", ".htm"}
        ]

        # Content that is not written to disk has an empty `save_as` value
        return [Path(save_as).as_posix() for save_as in files if save_as]

    @staticmethod
    def build_glob(files: list[str]) -> str:
        """Build a glob pattern that matches only the given files."""
        escaped_files = (
            "".join(f"\\{char}" if char in GLOB_CHARACTERS else char for char in file)
            for file in files
        )
        return f"{{{','.join(escaped_files)}}}"
