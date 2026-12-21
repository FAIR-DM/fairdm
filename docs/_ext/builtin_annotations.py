"""Leave builtin classes in signatures, such as ``type[Model]``, as plain text.

Sphinx resolves a class named in a signature by searching every documented object
whose name ends in that word. For ``type`` that finds the ``type`` field of every
model, form and serializer in the API reference, so the annotation links to one of
them at random and the build warns that the reference is ambiguous. A builtin class
has no page in this site, so its name is left unlinked, which is how Sphinx shows
builtins it cannot find.
"""

import builtins
import inspect

from docutils import nodes
from sphinx import addnodes
from sphinx.application import Sphinx


def unlink_builtin_classes(app: Sphinx, doctree: nodes.document) -> None:
    """Replace each reference to a builtin class in ``doctree`` with its text."""
    for ref in list(doctree.findall(addnodes.pending_xref)):
        target = ref.get("reftarget", "")
        if (
            ref.get("refdomain") == "py"
            and ref.get("reftype") == "class"
            and inspect.isclass(getattr(builtins, target, None))
        ):
            ref.replace_self(nodes.Text(ref.astext()))


def setup(app: Sphinx) -> dict[str, bool]:
    """Register the handler with Sphinx."""
    app.connect("doctree-read", unlink_builtin_classes)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
