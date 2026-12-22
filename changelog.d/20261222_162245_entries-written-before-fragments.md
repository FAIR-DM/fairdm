### Security

- **A plugin page refuses a record it cannot look up.** An error raised while a plugin page looks up its record now propagates, and a page mounted on a record type whose `get_base_object()` finds no record answers 404. Until now any such error was treated as "no record", the visibility check let a missing record through, and the page opened. Nothing FairDM ships raised one, but a portal's own plugin could. A page mounted on no model still opens without a record.
