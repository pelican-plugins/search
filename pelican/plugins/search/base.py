"""Base generator shared by the supported search engines."""


class SearchGenerator:
    """Collect the content that should be made searchable."""

    def __init__(self, context, settings, path, theme, output_path, *null):
        self.output_path = output_path
        self.context = context
        self.content = settings.get("PATH")
        self.tpages = settings.get("TEMPLATE_PAGES")

    def get_pages(self) -> list:
        """Return the published pages and articles, including article translations."""
        pages = self.context["pages"] + self.context["articles"]

        for article in self.context["articles"]:
            pages += article.translations

        return pages
