import json
import logging
import subprocess
from types import SimpleNamespace

import pytest
from pytest_mock import MockerFixture
import rtoml

from pelican import Pelican
from pelican.plugins.search.pagefind import PagefindGenerator
from pelican.plugins.search.search import get_generators
from pelican.plugins.search.stork import StorkGenerator
from pelican.settings import read_settings


def make_generator(output_path="output", pages=(), articles=(), **settings):
    """Create a generator for the given content."""
    settings.setdefault("TEMPLATE_PAGES", {})
    return PagefindGenerator(
        context={"pages": list(pages), "articles": list(articles)},
        settings=settings,
        path=None,
        theme=None,
        output_path=output_path,
    )


def make_content(save_as, translations=()):
    """Create a stand-in for an article or page."""
    return SimpleNamespace(save_as=save_as, translations=list(translations))


class TestSearchProvider:
    """Test choosing a generator via the `SEARCH_PROVIDER` setting."""

    @pytest.mark.parametrize(
        "settings, expected",
        [
            ({}, StorkGenerator),
            ({"SEARCH_PROVIDER": "stork"}, StorkGenerator),
            ({"SEARCH_PROVIDER": "pagefind"}, PagefindGenerator),
        ],
    )
    def test_provider_selects_generator(self, settings, expected):
        assert get_generators(SimpleNamespace(settings=settings)) is expected

    def test_unknown_provider(self):
        with pytest.raises(ValueError, match="Unknown SEARCH_PROVIDER: 'foo'"):
            get_generators(SimpleNamespace(settings={"SEARCH_PROVIDER": "foo"}))


class TestPagefindGenerator:
    """Test the Pagefind generator."""

    def test_input_files(self):
        generator = make_generator(
            pages=[
                make_content("pages/about.html", [make_content("pages/about-fr.html")]),
                make_content(""),
            ],
            articles=[make_content("a.html", [make_content("a-fr.html")])],
            TEMPLATE_PAGES={"books.html": "books.html", "robots.txt": "robots.txt"},
        )
        assert generator.get_input_files() == [
            "pages/about.html",
            "a.html",
            "a-fr.html",
            "pages/about-fr.html",
            "books.html",
        ]

    def test_glob_escapes_special_characters(self):
        glob = PagefindGenerator.build_glob(["a.html", "b/{c}, [d].html"])
        assert glob == r"{a.html,b/\{c\}\, \[d\].html}"

    def test_settings_file(self, tmp_path, mocker: MockerFixture):
        mocker.patch.object(PagefindGenerator, "build_search_index")
        options = {"exclude_selectors": [".toc"]}
        generator = make_generator(
            tmp_path, articles=[make_content("ü.html")], PAGEFIND_OPTIONS=options
        )
        generator.generate_output(writer=None)

        assert rtoml.load(tmp_path / "pagefind.toml") == {
            "exclude_selectors": [".toc"],
            "glob": "{ü.html}",
            "site": ".",
        }
        assert options == {"exclude_selectors": [".toc"]}

    def test_glob_can_be_overridden(self, tmp_path, mocker: MockerFixture):
        mocker.patch.object(PagefindGenerator, "build_search_index")
        generator = make_generator(tmp_path, PAGEFIND_OPTIONS={"glob": "**/*.html"})
        generator.generate_output(writer=None)
        assert rtoml.load(tmp_path / "pagefind.toml")["glob"] == "**/*.html"

    def test_serve_is_rejected(self):
        with pytest.raises(ValueError, match="`serve` option is not supported"):
            make_generator(PAGEFIND_OPTIONS={"serve": True})

    def test_no_content(self, caplog, mocker: MockerFixture):
        build_index_mock = mocker.patch.object(PagefindGenerator, "build_search_index")
        make_generator().generate_output(writer=None)
        assert "found no content to index" in caplog.text
        build_index_mock.assert_not_called()

    @pytest.mark.parametrize("get_executable", [None, lambda: None])
    def test_pagefind_not_installed(self, mocker: MockerFixture, get_executable):
        mocker.patch("pelican.plugins.search.pagefind.get_executable", get_executable)
        mocker.patch("pelican.plugins.search.pagefind.which", return_value=None)
        with pytest.raises(Exception, match="Pagefind must be installed"):
            make_generator().build_search_index()

    def test_pagefind_found_on_path(self, tmp_path, mocker: MockerFixture):
        executable = str((tmp_path / "pagefind").resolve())
        mocker.patch("pelican.plugins.search.pagefind.get_executable", None)
        mocker.patch(
            "pelican.plugins.search.pagefind.which",
            side_effect={"pagefind": executable}.get,
        )
        assert make_generator().get_pagefind_path() == executable

    def test_warnings_are_logged(self, caplog, mocker: MockerFixture):
        mocker.patch.object(PagefindGenerator, "get_pagefind_path")
        mocker.patch(
            "pelican.plugins.search.pagefind.subprocess.run",
            return_value=subprocess.CompletedProcess([], 0, "foo", "bar"),
        )
        with caplog.at_level(logging.DEBUG):
            make_generator().build_search_index()
        assert [(r.levelname, r.getMessage()) for r in caplog.records] == [
            ("DEBUG", "Search plugin reported foo"),
            ("WARNING", "Search plugin reported bar"),
        ]


class TestPagefindIndex:
    """Test building an index with Pagefind itself."""

    @pytest.fixture(autouse=True)
    def require_pagefind(self):
        pytest.importorskip("pagefind_bin")

    def test_only_published_content_is_indexed(self, tmp_path):
        content = tmp_path / "content"
        (content / "pages").mkdir(parents=True)
        (content / "pages" / "about.md").write_text("Title: About\n\nHello")
        for status in ("published", "draft", "hidden"):
            (content / f"{status}.md").write_text(
                f"Title: {status}\nDate: 2026-01-01\nStatus: {status}\n\nHello"
            )
        output = tmp_path / "output"
        settings = read_settings(
            override={
                "PATH": str(content),
                "OUTPUT_PATH": str(output),
                "PLUGINS": ["search"],
                "SEARCH_PROVIDER": "pagefind",
                "TIMEZONE": "UTC",
            }
        )
        Pelican(settings).run()

        assert (output / "drafts" / "draft.html").exists()
        entry = json.loads((output / "pagefind" / "pagefind-entry.json").read_text())
        # The published article and the page
        assert entry["languages"]["en"]["page_count"] == 2  # noqa: PLR2004

    def test_failure(self, tmp_path):
        generator = make_generator(tmp_path, articles=[make_content("missing.html")])
        with pytest.raises(Exception, match="not able to build an index"):
            generator.generate_output(writer=None)
