#!/usr/bin/env python3
"""Validate Zensical's LLM index and Markdown exports after a site build.

The shared build runs this read-only check after building the site. It uses the
llmstxt section selectors and excluded source patterns from the Zensical
configuration to check that:

* Every Markdown source and published notebook is selected or excluded, but
  not both.
* Selected pages have nonempty exports linked from a nonempty index, while
  excluded pages are not linked from it.
* No ``llms-full.txt`` aggregate is present.

Links other than those for selected and excluded exports, fragments, and links
inside exported pages are not validated. No artifacts are rewritten. Failures
are reported as ``ValidationError`` and cause a nonzero exit status.
"""

import argparse
import fnmatch
import tomllib
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from urllib.parse import quote, unquote, urljoin, urlsplit

import markdown


class ValidationError(RuntimeError):
    """Raised when an LLM documentation artifact is invalid."""


class IndexLinks(HTMLParser):
    """Collect link destinations from the rendered Markdown index."""

    def __init__(self):
        super().__init__()
        self.destinations: list[str] = []

    def handle_starttag(self, tag, attrs):
        """Collect href attributes from anchor tags."""
        attributes = dict(attrs)
        if tag == "a" and "href" in attributes:
            self.destinations.append(attributes["href"])

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)


def _url_key(url):
    """Compare URL paths regardless of escaping, query strings or fragments."""
    parsed = urlsplit(url)
    scheme = parsed.scheme.lower()
    port = parsed.port
    if port is None:
        port = {"http": 80, "https": 443}.get(scheme)
    return (
        scheme,
        parsed.hostname,
        port,
        parsed.username,
        parsed.password,
        tuple(unquote(segment) for segment in parsed.path.split("/")),
    )


def _index_links(site_url, index_name, content):
    """Resolve Markdown links relative to the index without checking targets."""
    index_url = urljoin(site_url.rstrip("/") + "/", quote(index_name, safe="/"))
    links = IndexLinks()
    links.feed(markdown.markdown(content, extensions=["fenced_code"]))
    targets = set()
    for destination in links.destinations:
        try:
            targets.add(_url_key(urljoin(index_url, destination)))
        except ValueError as error:
            raise ValidationError(
                f"{index_name}: invalid link {destination!r}: {error}"
            ) from error
    return targets


def _settings(configuration):
    """Extract and validate the configured selectors and exclusion patterns."""
    try:
        sections = configuration["plugins"]["llmstxt"]["sections"]
        excluded = configuration["extra"]["llmstxt"]["excluded_sources"]
    except (KeyError, TypeError) as error:
        raise ValidationError(
            "Zensical config must define llmstxt sections and extra.llmstxt.excluded_sources."
        ) from error
    if not isinstance(sections, dict) or not isinstance(excluded, list):
        raise ValidationError("Invalid llmstxt sections or excluded_sources configuration.")
    selectors = []
    for section, entries in sections.items():
        if not isinstance(entries, list):
            raise ValidationError(f"Invalid llmstxt page list in section {section!r}.")
        for entry in entries:
            if isinstance(entry, str):
                selector = entry
            elif isinstance(entry, dict) and len(entry) == 1:
                selector = next(iter(entry))
            else:
                raise ValidationError(f"Invalid llmstxt selector in section {section!r}: {entry!r}")
            selectors.append(selector)
    for pattern in selectors + excluded:
        if (
            not isinstance(pattern, str)
            or not pattern
            or "\\" in pattern
            or PurePosixPath(pattern).is_absolute()
            or ".." in PurePosixPath(pattern).parts
        ):
            raise ValidationError(f"Invalid documentation source pattern: {pattern!r}")
    return selectors, excluded


def _published_notebooks(source_root, plugins):
    """Find notebook pages using Zensical's Jupyter include and ignore rules."""
    if "mkdocs-jupyter" not in plugins:
        return set()
    jupyter = plugins["mkdocs-jupyter"]
    if not isinstance(jupyter, dict):
        raise ValidationError("mkdocs-jupyter configuration must be a mapping.")
    if not jupyter.get("enabled", True):
        return set()
    include = jupyter.get("include", ["*.ipynb"])
    ignore = jupyter.get("ignore", [])
    for patterns in (include, ignore):
        if not isinstance(patterns, list) or not all(
            isinstance(pattern, str) and pattern for pattern in patterns
        ):
            raise ValidationError("mkdocs-jupyter include and ignore must be lists of path patterns.")

    notebooks = set()
    for path in source_root.rglob("*.ipynb"):
        relative = path.relative_to(source_root)
        if (
            path.suffix != ".ipynb"
            or path.is_symlink()
            or not path.is_file()
            or any(part.startswith(".") for part in relative.parts)
        ):
            continue
        # Zensical 0.1.8 matches against the full path with pathlib.Path.match.
        try:
            if any(path.match(pattern) for pattern in include) and not any(
                path.match(pattern) for pattern in ignore
            ):
                notebooks.add(relative.as_posix())
        except ValueError as error:
            raise ValidationError(f"Invalid mkdocs-jupyter path pattern: {error}") from error
    return notebooks


def _selected_sources(sources, selectors):
    """Return the documentation sources matched by the index selectors.

    Like Zensical, treat a selector as a glob only when it contains ``*``;
    each selector must match at least one source.
    """
    selected = set()
    for pattern in selectors:
        # Zensical treats a selector as a glob only when it contains '*'.
        if "*" in pattern:
            matches = {source for source in sources if fnmatch.fnmatchcase(source, pattern)}
        else:
            matches = {pattern} & sources
        if not matches:
            raise ValidationError(f"Selected documentation pattern {pattern!r} matches no published source.")
        selected.update(matches)
    return selected


def _excluded_sources(source_root, patterns, notebooks):
    """Expand exclusion globs into safe source paths relative to the root."""
    excluded = set()
    for pattern in patterns:
        try:
            candidates = source_root.glob(pattern)
            for path in candidates:
                relative = path.relative_to(source_root).as_posix()
                if path.suffix.lower() != ".md" and relative not in notebooks:
                    continue
                if not path.is_file():
                    continue
                if path.is_symlink() or not path.resolve().is_relative_to(source_root):
                    raise ValidationError(f"Excluded documentation source escapes source directory: {path}")
                excluded.add(relative)
        except (NotImplementedError, ValueError) as error:
            raise ValidationError(f"Invalid excluded documentation pattern {pattern!r}: {error}") from error
    return excluded


def _export_path(source, directory_urls):
    """Map a source path to its expected Zensical Markdown export path."""
    source_path = PurePosixPath(source)
    if source_path.name in {"README.md", "README.ipynb"}:
        return source_path.with_name("index.md")
    if not directory_urls or source_path.name in {"index.md", "index.ipynb"}:
        return source_path.with_suffix(".md")
    return source_path.with_suffix("") / "index.md"


def _read_index(site_root, index_name):
    """Read the built index and reject missing, empty or unwanted artifacts."""
    index_relative = Path(index_name)
    if index_relative.is_absolute() or ".." in index_relative.parts:
        raise ValidationError(f"Index path must stay inside the site: {index_name!r}")
    index = (site_root / index_relative).resolve()
    if not index.is_relative_to(site_root) or not index.is_file():
        raise ValidationError(f"Built native index does not exist or escapes the site: {index_name}")
    content = index.read_text(encoding="utf-8")
    if not content.strip():
        raise ValidationError(f"Built native index is empty: {index_name}")
    if (site_root / "llms-full.txt").exists():
        raise ValidationError("The built site must not contain llms-full.txt; disable full_output.")
    return content


def _validate_source_coverage(source_root, configuration):
    """Check configuration and classify every source as selected or excluded."""
    selectors, excluded_patterns = _settings(configuration)
    notebooks = _published_notebooks(source_root, configuration["plugins"])
    sources = notebooks | {
        path.relative_to(source_root).as_posix()
        for path in source_root.rglob("*.md")
        if path.is_file() and not path.is_symlink()
    }
    selected = _selected_sources(sources, selectors)
    excluded = _excluded_sources(source_root, excluded_patterns, notebooks)
    overlap = sorted(selected & excluded)
    if overlap:
        raise ValidationError("Documentation sources are both selected and excluded: " + ", ".join(overlap))
    unclassified = sorted(sources - selected - excluded)
    if unclassified:
        raise ValidationError(
            "Documentation sources must be selected for llms.txt or explicitly excluded: "
            + ", ".join(unclassified)
        )
    return selected, excluded


def _validate_exports(site_root, site_url, index_name, content, configuration, selected, excluded):
    """Check selected and excluded export paths against the index links."""
    targets = _index_links(site_url, index_name, content)
    base_url = site_url.rstrip("/") + "/"
    directory_urls = configuration.get("use_directory_urls", True)
    if not isinstance(directory_urls, bool):
        raise ValidationError("use_directory_urls must be a boolean.")
    for source in sorted(selected):
        export_path = _export_path(source, directory_urls)
        export = (site_root / export_path).resolve()
        if not export.is_relative_to(site_root) or not export.is_file():
            raise ValidationError(f"Selected source {source!r} has no generated Markdown export.")
        if not export.read_bytes().strip():
            raise ValidationError(f"Selected source {source!r} has an empty Markdown export.")
        if _url_key(urljoin(base_url, quote(export_path.as_posix(), safe="/"))) not in targets:
            raise ValidationError(f"Selected Markdown export is missing from {index_name}: {source}")
    for source in sorted(excluded):
        export_path = _export_path(source, directory_urls)
        if _url_key(urljoin(base_url, quote(export_path.as_posix(), safe="/"))) in targets:
            raise ValidationError(f"Excluded source is listed in {index_name}: {source}")


def validate_site(site_dir, site_url, configuration, source_dir, index_name="llms.txt"):
    """Validate index destinations, source coverage and selected exports.

    Paths are resolved against the provided site and source directories.
    Raise ``ValidationError`` on an invalid artifact or configuration; leave
    the site unchanged on both success and failure.
    """
    site_root = Path(site_dir).resolve()
    source_root = Path(source_dir).resolve()
    if not site_root.is_dir():
        raise ValidationError(f"Built site directory does not exist: {site_root}")
    if not source_root.is_dir():
        raise ValidationError(f"Documentation source directory does not exist: {source_root}")

    content = _read_index(site_root, index_name)
    selected, excluded = _validate_source_coverage(source_root, configuration)
    _validate_exports(site_root, site_url, index_name, content, configuration, selected, excluded)


def main(argv=None):
    """Load CLI options and configuration, then report validation results."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site-dir", default="site")
    parser.add_argument("--config", default="zensical.toml")
    parser.add_argument("--index", default="llms.txt")
    args = parser.parse_args(argv)
    config_path = Path(args.config)
    try:
        with config_path.open("rb") as file:
            configuration = tomllib.load(file)
        site_url = configuration.get("site_url")
        source_dir = configuration.get("docs_dir", "docs")
        if not isinstance(site_url, str) or not site_url:
            raise ValidationError(f"Zensical config {config_path} has no valid site_url.")
        if not isinstance(source_dir, str) or not source_dir:
            raise ValidationError(f"Zensical config {config_path} has no valid docs_dir.")
        source_dir = config_path.resolve().parent / source_dir
        validate_site(args.site_dir, site_url, configuration, source_dir, args.index)
    except (OSError, UnicodeError, tomllib.TOMLDecodeError, ValidationError) as error:
        parser.exit(1, f"LLM artifact validation failed: {error}\n")
    print("LLM index and selected artifacts validated.")


if __name__ == "__main__":
    main()
