"""Representations of one record: the formats a record's metadata can be read in.

Prototype. One registry (:mod:`.registry`) says which formats exist and which records each
applies to. The API serves every format from the record's own address (``?format=<key>`` or
an ``Accept`` header), the overview page lists them in its Metadata menu, and the page itself
answers a request for a format by redirecting to that address.
"""
