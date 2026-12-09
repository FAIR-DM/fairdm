# Accessibility and languages

A research data portal should work for everyone in the community it serves, so FairDM treats
accessibility and translation as part of how the framework is built, not as additions to it.

## Accessible by default

Many of the organisations that run research data portals are required to make them accessible.
In the European Union, the Web Accessibility Directive obliges the websites of public sector
bodies, a category that takes in many universities and research institutes, to meet a technical
standard of accessibility and to publish a statement of where they fall short
{cite:p}`eu2016wad`. The Web Content Accessibility Guidelines (WCAG) set out what that standard
asks of a web page, from text alternatives and keyboard operation to colour contrast and readable
structure {cite:p}`w3c2024wcag22`. A portal built on inaccessible software would inherit the
problem with no easy way to fix it.

FairDM aims for as much accessibility as it can achieve, and treats any step backwards as a bug
rather than a missing nicety. Much of this comes from django-mvp, the application shell that
draws every page. Its components render valid, semantic HTML, can be operated from the keyboard
and carry the ARIA attributes that assistive technology needs wherever the markup alone doesn't
say what an element is. Decisions about accessibility are recorded and tested. A region of a page
that scrolls on its own, such as a wide table, can be reached by keyboard and is announced by
name to screen readers, because otherwise a keyboard user in some browsers could never move past
its first screen. FairDM's own pages are held to the same standard. No framework can promise that
every portal built on it is fully accessible, since a portal's own pages, content and colours
are its own, but a community starts from a base designed with accessibility in mind and is
measured against the same guidelines.

## Built for translation

Research communities rarely share a single language, and a portal should be usable in the
language of the people who contribute to it. FairDM is written so that everything it shows can be
translated. Its development rules require every piece of interface text to be marked for
translation with Django's standard translation system, and a change that adds text which can't be
translated isn't accepted. Some of the text a portal's administrators enter themselves, such as
the portal's name, can already be held in several languages.

*(Planned)* The translations themselves. They will follow the 1.0 release, once the framework is
stable enough that its text no longer changes from one version to the next, and will bring the
interface in contributors' own languages along with their regional conventions for dates and
numbers.
