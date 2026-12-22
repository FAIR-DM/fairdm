"""Tests for the form base classes in ``fairdm/forms/base.py``."""

from django import forms
from django.template import Context, Template
from django.utils.safestring import mark_safe

from fairdm.forms import Form


def render_crispy(form):
    return Template("{% load crispy_forms_tags %}{% crispy form %}").render(
        Context({"form": form})
    )


class TestFormHelpText:
    def test_markup_in_help_text_is_escaped(self):
        class NoteForm(Form):
            note = forms.CharField()

            class Meta:
                help_text = "<em>Read</em> this first"

        html = render_crispy(NoteForm())

        assert "<em>Read</em>" not in html
        assert "&lt;em&gt;Read&lt;/em&gt; this first" in html

    def test_help_text_marked_safe_keeps_its_markup(self):
        class NoteForm(Form):
            note = forms.CharField()

            class Meta:
                help_text = mark_safe("<em>Read</em> this first")

        html = render_crispy(NoteForm())

        assert "<em>Read</em> this first" in html
