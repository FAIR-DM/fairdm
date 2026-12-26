"""Every file the portal developer guides include loads, and shows what the page means.

Checks the ``literalinclude`` blocks of every guide in
``docs/portal-developers/guides/`` except ``deployment.md``: each included file is
loaded, and each range of a Python file reads as Python that starts at its imports.
"""

import ast
import builtins
import importlib
import re
import runpy
from pathlib import Path

import pytest
import rdflib
import yaml
from django.template import engines
from sphinx.config import Config
from sphinx.directives.code import LiteralIncludeReader

GUIDES = Path(__file__).resolve().parents[2] / "guides"
EXAMPLE = Path(__file__).resolve().parents[1]
PAGES = sorted(page for page in GUIDES.glob("*.md") if page.name != "deployment.md")
INCLUDE = re.compile(r"```\{literalinclude\} (\S+)\n((?::[\w-]+:.*\n)*)")


def unquote(value):
    """An option's value as the page's parser reads it, without YAML's quotes."""
    if value and value[:1] in "\"'" and value[:1] == value[-1:]:
        return yaml.safe_load(value)
    return value


def includes():
    """Every ``literalinclude`` of the guides, as (page, path, options)."""
    found = []
    for page in PAGES:
        for target, block in INCLUDE.findall(page.read_text(encoding="utf-8")):
            options = {
                key: unquote(value)
                for key, value in re.findall(r":([\w-]+): ?(.*)", block)
            }
            found.append((page.name, (GUIDES / target).resolve(), options))
    return found


def shown(path, options):
    """The text a page shows of a file, read the way Sphinx reads it."""
    reader_options = {
        key: value
        for key, value in options.items()
        if key in {"lines", "start-at", "start-after", "end-at", "end-before"}
    }
    if "dedent" in options:
        reader_options["dedent"] = int(options["dedent"])
    config = Config()
    config.source_encoding = "utf-8-sig"
    text, _ = LiteralIncludeReader(str(path), reader_options, config).read()
    return text


def load(path):
    """Load an included file the way its kind is loaded, so a broken one fails."""
    relative = path.relative_to(EXAMPLE) if EXAMPLE in path.parents else None
    if (
        path.suffix == ".py"
        and relative
        and relative.parts[0] in {"guides", "sediments"}
    ):
        importlib.import_module(".".join(relative.with_suffix("").parts))
    elif path.suffix == ".py" and relative == Path("config/urls.py"):
        assert runpy.run_path(str(path))["urlpatterns"]
    elif path.suffix == ".py":
        # Settings modules run inside `fairdm.setup()`, which the example's other
        # test runs in a process of its own. Here they need only parse.
        ast.parse(path.read_text(encoding="utf-8"))
    elif path.suffix == ".html":
        engines["django"].from_string(path.read_text(encoding="utf-8"))
    elif path.suffix == ".ttl":
        assert len(rdflib.Graph().parse(path, format="turtle"))
    elif path.suffix in {".yaml", ".yml"}:
        assert yaml.safe_load(path.read_text(encoding="utf-8"))
    else:
        pytest.fail(f"No loader for {path.name}")


def unbound_names(tree):
    """The names a piece of code reads that nothing in it binds or imports."""
    bound, read = set(dir(builtins)), set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            (read if isinstance(node.ctx, ast.Load) else bound).add(node.id)
        elif isinstance(node, ast.alias):
            bound.add((node.asname or node.name).split(".")[0])
        elif isinstance(node, ast.FunctionDef | ast.ClassDef):
            bound.add(node.name)
        elif isinstance(node, ast.arg):
            bound.add(node.arg)
    return read - bound


INCLUDES = includes()
IDS = [f"{page}:{path.name}:{index}" for index, (page, path, _) in enumerate(INCLUDES)]


class TestEveryIncludedFile:
    """Each file a guide includes exists and loads."""

    def test_the_guides_include_files(self):
        assert len(PAGES) == 9
        assert len(INCLUDES) > 30

    @pytest.mark.parametrize(("page", "path", "options"), INCLUDES, ids=IDS)
    def test_the_file_loads(self, page, path, options):
        assert path.is_file(), f"{page} includes {path}, which does not exist"

        load(path)


class TestEveryIncludedRange:
    """Each range a guide shows is there, and a Python range starts at its imports."""

    @pytest.mark.parametrize(("page", "path", "options"), INCLUDES, ids=IDS)
    def test_the_range_is_found(self, page, path, options):
        text = shown(path, options)

        assert text.strip(), f"{page} shows nothing of {path.name}"
        if path.suffix == ".py" and "dedent" not in options:
            tree = ast.parse(text)
            whole = text.strip() == path.read_text(encoding="utf-8").strip()
            if not whole and EXAMPLE / "guides" in path.parents:
                assert isinstance(tree.body[0], ast.Import | ast.ImportFrom), (
                    f"{page} shows {path.name} from {text.splitlines()[0]!r}"
                )
                assert unbound_names(tree) == set(), f"{page} leaves out an import"

    def test_no_guide_pastes_python(self):
        pasted = {
            page.name: page.read_text(encoding="utf-8").count("```python")
            for page in PAGES
        }

        assert pasted == dict.fromkeys(pasted, 0)
