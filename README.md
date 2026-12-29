# Search: A Plugin for Pelican

[![Build Status](https://img.shields.io/github/actions/workflow/status/pelican-plugins/search/main.yml?branch=main)](https://github.com/pelican-plugins/search/actions)
[![PyPI Version](https://img.shields.io/pypi/v/pelican-search)](https://pypi.org/project/pelican-search/)
[![Downloads](https://img.shields.io/pypi/dm/pelican-search)](https://pypi.org/project/pelican-search/)
![License](https://img.shields.io/pypi/l/pelican-search?color=blue)

This plugin generates an index for searching content on a Pelican-powered site.


## Why would you want this?

Static sites are, well, static… and thus usually don’t have an application server component that could be used to power site search functionality. Rather than give up control (and privacy) to third-party search engine corporations, this plugin adds elegant and self-hosted site search capability to your site. Last but not least, searches are **really** fast. 🚀

Want to see just _how_ fast? Try it out for yourself. Following are some sites that use this plugin:

* [Justin Mayer](https://justinmayer.com)
* [Open Source Alternatives](https://opensourcealternatives.org)


## Installation

This plugin can generate a search index using either of the following search engines:

* [Stork](https://stork-search.net/), which is the default but is no longer actively developed.
* [Pagefind](https://pagefind.app/), which is actively developed and can be installed along with this plugin.

To install this plugin along with Pagefind:

    python -m pip install "pelican-search[pagefind]"

To use Stork instead, first [install Stork](#installing-stork), and then install this plugin via:

    python -m pip install pelican-search

## Choosing a Search Engine

Add the `SEARCH_PROVIDER` setting to your Pelican config. This determines the search engine used to generate the index: either `"pagefind"` or `"stork"`.

**Example**:

```python
SEARCH_PROVIDER = "pagefind"
```

This setting only determines how the search index is generated. Each search engine has its own search interface, so your theme must also include the matching markup, as described in the relevant section below.

## Using Stork

### Installing Stork

Follow the [Stork installation instructions](https://stork-search.net/docs/install) to install this required command-line tool and ensure it is available within `/usr/local/bin/` or another `$PATH`-accessible location of your choosing. For example, Stork can be installed on macOS (Intel) via:

    export STORKVERSION="v1.5.0"
    wget -O /usr/local/bin/stork https://files.stork-search.net/releases/$STORKVERSION/stork-macos-10-15
    chmod +x /usr/local/bin/stork

For macOS on ARM, install via Homebrew:

    brew install stork-search/stork-tap/stork

Confirm that Stork is properly installed via:

    stork --help

### Settings

Stork’s behavior can be customized via the following Pelican settings, shown with their default values.

#### `STORK_INPUT_OPTIONS = {}`

In addition to plain-text files, Stork can recognize and index HTML and Markdown-formatted content. The default behavior of this plugin is to index generated HTML files, since Stork is good at extracting content from tags, scripts, and styles. But that mode may require a slight theme modification that isn’t necessary when indexing Markdown source (see HTML selector setting below). That said, indexing Markdown means that markup information may not be removed from the indexed content and will thus be visible in the search preview results. With that caveat aside, if you want to index Markdown source content files instead of the generated HTML output, you can set `base_directory` to your content path.

Any other setting then the output path will toggle the plugin to switch to "source" mode.

**Example**:

```python
STORK_INPUT_OPTIONS = {
    "base_directory" : PATH
}
```

##### Stork HTML Selector

By default, Stork looks for `<main>[…]</main>` tags to determine where your main content is located. If such tags do not already exist in your theme’s template files, you can either (1) add `<main>` tags or (2) change the HTML selector that Stork should look for.

To use the default `main` selector, in each of your theme’s relevant template files, wrap the content you want to index with `<main>` tags. For example:

`article.html`:

```jinja
<main>
{{ article.content }}
</main>
```

`page.html`:

```jinja
<main>
{{ page.content }}
</main>

```

For more information, refer to [Stork’s documentation on HTML tag selection](https://stork-search.net/docs/html).

**Example**:

To set it to a different selector (for example, `primary`), you can set it like this:

```python
STORK_INPUT_OPTIONS = {
    "html_selector" : "primary"
}
```

Additional [Input Options](https://stork-search.net/docs/config-ref) can be added here as a `dict`.

**Example**:

```python
STORK_INPUT_OPTIONS = {
    "url_prefix" : SITEURL
}
```

#### `STORK_OUTPUT_OPTIONS = {}`

[Output Options](https://stork-search.net/docs/config-ref) can be configured as a `dict`.
Keep in mind that keys are case-sensitive and must be lower case.

**Example**:

```python
STORK_OUTPUT_OPTIONS = {
    "debug" : True
}
```

### Static Assets

There are two options for serving the necessary JavaScript, WebAssembly, and CSS static assets:

1. Use a content delivery network (CDN) to serve Stork’s static assets
2. Self-host the Stork static assets

The first option is easier to set up. The second option is provided for folks who prefer to self-host everything. After you have decided which option you prefer, follow the relevant section’s instructions below.

#### Static Assets — Option 1: Use CDN

##### CSS

Add the Stork CSS before the closing `</head>` tag in your theme’s base template file, such as `base.html`:

```html
<link rel="stylesheet" href="https://files.stork-search.net/basic.css" />
```

If your theme supports dark mode, you may want to also add Stork’s dark CSS file:

```html
<link
    rel="stylesheet"
    media="screen and (prefers-color-scheme: dark)"
    href="https://files.stork-search.net/dark.css"
/>
```

##### JavaScript

Add the following script tags to your theme’s base template, just before your closing `</body>` tag, which will load the most recent Stork module along with the matching WASM binary:

```html
<script src="https://files.stork-search.net/releases/v1.5.0/stork.js"></script>
<script>
    stork.register("sitesearch", "{{ SITEURL }}/search-index.st");
</script>
```

#### Static Assets — Option 2: Self-Host

Download the Stork JavaScript, WebAssembly, and CSS files and put them in your theme’s respective static asset directories:

```shell
export STORKVERSION="v1.5.0"
cd $YOUR-THEME-DIR
mkdir -p static/{js,css}
wget -O static/js/stork.js https://files.stork-search.net/releases/$STORKVERSION/stork.js
wget -O static/js/stork.js.map https://files.stork-search.net/releases/$STORKVERSION/stork.js.map
wget -O static/js/stork.wasm https://files.stork-search.net/releases/$STORKVERSION/stork.wasm
wget -O static/css/stork.css https://files.stork-search.net/basic.css
wget -O static/css/stork-dark.css https://files.stork-search.net/dark.css
```

##### CSS

Add the Stork CSS before the closing `</head>` tag in your theme’s base template file, such as `base.html`:

```jinja
<link rel="stylesheet" href="{{ SITEURL }}/{{ THEME_STATIC_DIR }}/css/stork.css">
```

If your theme supports dark mode, you may want to also add Stork’s dark CSS file:

```jinja
<link rel="stylesheet" media="screen and (prefers-color-scheme: dark)" href="{{ SITEURL }}/{{ THEME_STATIC_DIR }}/css/stork-dark.css">
```

##### JavaScript & WebAssembly

Add the following script tags to your theme’s base template file, such as `base.html`, just before the closing `</body>` tag:

```jinja
<script src="{{ SITEURL }}/{{ THEME_STATIC_DIR }}/js/stork.js"></script>
<script>
    stork.initialize("{{ SITEURL }}/{{ THEME_STATIC_DIR }}/js/stork.wasm")
    stork.downloadIndex("sitesearch", "{{ SITEURL }}/search-index.st")
    stork.attach("sitesearch")
</script>
```

#### Search Input Form

Decide in which place(s) on your site you want to put your search field, such as your `index.html` template file. Then add the search field to the template:

```html
Search: <input data-stork="sitesearch" />
<div data-stork="sitesearch-output"></div>
```

For more information regarding this topic, see the [Stork search interface documentation](https://stork-search.net/docs/interface).

### Deployment

Ensure your production web server serves the WebAssembly file with the `application/wasm` MIME type. For folks using older versions of Nginx, that might look like the following:

```nginx
…
http {
    …
    include             mime.types;
    # Types not included in older Nginx versions:
    types {
        application/wasm                                 wasm;
    }
    …
}
```

For other self-hosting considerations, see the [Stork self-hosting documentation](https://stork-search.net/docs/self-hosting).

## Using Pagefind

If you prefer not to install Pagefind via `pelican-search[pagefind]`, you can instead [install it separately](https://pagefind.app/docs/installation/), as long as it is available on your `$PATH`.

Each time your site is generated, Pagefind indexes your published articles and pages (along with their translations), and any HTML [template pages](https://docs.getpelican.com/en/latest/settings.html#template-pages). Drafts and hidden content are not indexed. The index and the files needed by the search interface are written to the `pagefind` directory in your site’s output.

Pagefind does not remove files left over from previous indexes. To prevent them from accumulating, you can enable Pelican’s [`DELETE_OUTPUT_DIRECTORY`](https://docs.getpelican.com/en/latest/settings.html#basic-settings) setting.

### Pagefind Settings

#### `PAGEFIND_OPTIONS = {}`

Any of [Pagefind’s configuration options](https://pagefind.app/docs/config-options/) can be specified as a `dict`, using the names listed there under “Config Key”.

**Example**:

```python
PAGEFIND_OPTIONS = {
    "exclude_selectors": [".toc", ".related-posts"],
}
```

Some of Pagefind's options are handled differently by this plugin:

* `glob` defines a pattern that tells Pagefind which files to index. Pagefind's default is `**/*.html`, which would include drafts, hidden content, and index pages. Instead, by default, this plugin sets it to match only the files generated from your published articles and pages, their translations, and any HTML template pages. You can set it yourself to replace that list, if you want to match a different set of files.
* `serve` is not supported, as letting Pagefind start its server would keep Pelican from finishing site generation. Use `pelican --listen` instead.
* Relative paths are relative to your site’s output directory.

### Selecting Content

By default, Pagefind indexes everything inside the `<body>` tag except for elements such as `<nav>` and `<footer>`. It uses the first `<h1>` as the title of each search result, which in some themes is the name of the site.

To index only your main content, and to ensure that search results have the correct title, add `data-pagefind-body` and `data-pagefind-meta` attributes to your theme’s relevant template files. For example:

`article.html`:

```jinja
<main data-pagefind-body>
<h1 data-pagefind-meta="title">{{ article.title }}</h1>
{{ article.content }}
</main>
```

`page.html`:

```jinja
<main data-pagefind-body>
<h1 data-pagefind-meta="title">{{ page.title }}</h1>
{{ page.content }}
</main>
```

Once `data-pagefind-body` appears on any indexed page, **pages without it are no longer indexed**, so be sure to add it to every template whose content should be searchable.

For more information, refer to [Pagefind’s documentation on indexing](https://pagefind.app/docs/indexing/).

#### Result URLs

Pagefind derives the URL of each search result from the location of the generated file. If your site’s URLs differ from its file names — for example, if `ARTICLE_URL` omits the `.html` extension — add the correct URL inside the element that has the `data-pagefind-body` attribute. For example:

```jinja
<main data-pagefind-body>
<span data-pagefind-meta="url:{{ SITEURL }}/{{ article.url }}"></span>
<h1 data-pagefind-meta="title">{{ article.title }}</h1>
{{ article.content }}
</main>
```

### Search Interface

Pagefind’s search interface needs a CSS file and a JavaScript file on pages that contain a search field. To provide search on a page of its own, add a new template to your theme that extends the standard site header block from the base template:

`search.html`:

```jinja
{% extends "base.html" %}

{% block head %}
{{ super() }}
<link rel="stylesheet" href="{{ SITEURL }}/pagefind/pagefind-component-ui.css">
<script src="{{ SITEURL }}/pagefind/pagefind-component-ui.js" type="module"></script>
{% endblock %}

{% block content %}
<pagefind-config bundle-path="{{ SITEURL }}/pagefind/"></pagefind-config>
<pagefind-searchbox></pagefind-searchbox>
{% endblock %}
```

The `head` and `content` blocks are present in Pelican’s built-in themes. If your theme’s `base.html` uses different block names, adjust them to match.

Then tell Pelican to generate the page by adding it to your settings:

```python
TEMPLATE_PAGES = {
    "search.html": "search.html",
}
```

If you would rather have a search field on every page, such as in a header or sidebar, add the `<link>` and `<script>` tags before the closing `</head>` tag in `base.html` instead, and put the two `<pagefind-…>` tags where you want the search field to appear.

If you enable Pelican’s `RELATIVE_URLS` setting, `{{ SITEURL }}` will not work for the `bundle-path` and `url` values shown above. Replace it with your site’s full URL in both places.

For other ways to present search, such as in a modal dialog, see the [Pagefind documentation](https://pagefind.app/docs/).

## Contributing

Contributions are welcome and much appreciated. Every little bit helps. You can contribute by improving the documentation, adding missing features, and fixing bugs. You can also help out by reviewing and commenting on [existing issues][].

To start contributing to this plugin, review the [Contributing to Pelican][] documentation, beginning with the **Contributing Code** section.

## License

This project is licensed under the AGPL 3.0 license.

[Pelican plugins documentation]: https://docs.getpelican.com/en/latest/plugins.html
[existing issues]: https://github.com/pelican-plugins/search/issues
[Contributing to Pelican]: https://docs.getpelican.com/en/latest/contribute.html
