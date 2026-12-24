Release type: minor

- Add support for [Pagefind](https://pagefind.app) as an alternative to Stork, along with a new `SEARCH_PROVIDER` setting to choose between them. Stork remains the default.
- Add a `PAGEFIND_OPTIONS` setting to configure Pagefind, and a `pagefind` extra to install it: `python -m pip install "pelican-search[pagefind]"`
