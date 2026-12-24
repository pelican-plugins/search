"""Search plugin for Pelican to generate an index for static site searches.

Copyright (c) Justin Mayer
"""

from pelican import signals

from .pagefind import PagefindGenerator
from .stork import StorkGenerator

SEARCH_GENERATORS = {
    "pagefind": PagefindGenerator,
    "stork": StorkGenerator,
}

# O.G. generator class name retained for backwards compatibility
SearchSettingsGenerator = StorkGenerator


def get_generators(pelican):
    """Get the generator for the configured search provider."""
    provider = pelican.settings.get("SEARCH_PROVIDER", "stork")
    if provider not in SEARCH_GENERATORS:
        raise ValueError(
            f"Unknown SEARCH_PROVIDER: {provider!r}. "
            f"Supported providers: {', '.join(SEARCH_GENERATORS)}."
        )
    return SEARCH_GENERATORS[provider]


def register():
    """Register the plugin."""
    signals.get_generators.connect(get_generators)
