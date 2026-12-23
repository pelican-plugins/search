"""Search plugin for Pelican to generate an index for static site searches.

Copyright (c) Justin Mayer
"""

from pelican import signals

from .stork import StorkGenerator

# O.G. generator class name retained for backwards compatibility
SearchSettingsGenerator = StorkGenerator


def get_generators(generators):
    """Get the search index generator."""
    return StorkGenerator


def register():
    """Register the plugin."""
    signals.get_generators.connect(get_generators)
