"""Short examples for the records import reference page."""


def parse_file():
    """Read a small file into its headings and rows."""
    from fairdm.contrib.import_export.reader import FileReader

    raw = b"name,core_number\nCore 14,C-14\n"
    headings, rows = FileReader.parse(raw, "csv")[:2]
    return headings, rows


def job_properties(job):
    """Read what a job says about itself."""
    return {
        "type": job.type_name,
        "model": job.model.__name__,
        "running": job.is_running,
        "finished": job.is_finished,
        "writes": job.writes,
        "address": job.get_absolute_url(),
    }


def options_form():
    """Ask for the options and read the choices back."""
    from fairdm.contrib.import_export.forms import ImportOptionsForm

    form = ImportOptionsForm(brief=True)
    return form.chosen("add", "keep")


def reader_methods():
    """Ask the reader about a file name and a few cells."""
    from fairdm.contrib.import_export.reader import FileReader

    return {
        "format": FileReader.file_format("Cores.CSV"),
        "blank": FileReader.blank("  "),
        "text": FileReader.decode("Sedimentprobe für".encode("cp1252")),
    }


def matcher_methods(schema):
    """Find the column each heading of a file means."""
    from fairdm.contrib.import_export.matching import HeadingMatcher

    matcher = HeadingMatcher(schema)
    return {
        "normal": matcher.normalise("CORE-NUMBER"),
        "column": matcher.match("Core number").name,
        "columns": matcher.match_columns(["Name", "Core number", "Nonesuch"]),
    }


def resource_methods(dataset):
    """Build the resource of a type and start a new record in a dataset."""
    from fairdm.contrib.import_export.definitions import import_definitions

    definition = import_definitions.get("sedimentsample")
    resource = definition.resource(dataset, mode="add", empty="clear")
    record = resource.init_instance()
    return resource.mode, resource.empty, record.dataset == dataset


def run_members(job):
    """Check a job, then read where it stands."""
    from fairdm.contrib.import_export.runner import ImportRun

    run = ImportRun(job)
    run.check()
    job.refresh_from_db()
    return job.status, job.summary, run.progress()


def undo_methods(job, record):
    """Describe an imported job's undo without running it."""
    from fairdm.contrib.import_export.undo import ImportUndo

    undo = ImportUndo(job)
    return len(undo.digest(record)), undo.conflicts(lock=False)


def task_functions():
    """Call a task directly, as the worker does."""
    from fairdm.contrib.import_export import tasks

    return tasks.discard_stale_jobs(), tasks.STALE_DAYS


def page_addresses(dataset):
    """Give the address of the import pages of a dataset."""
    from fairdm.plugins import reverse

    return (
        reverse(dataset, "import", type="sedimentsample"),
        reverse(dataset, "imports"),
    )


def page_functions(request, dataset, definition):
    """Ask whether a person may import and where the records tab is."""
    from fairdm.contrib.import_export.plugins import (
        can_import,
        import_chooser,
        records_url,
    )

    chooser = import_chooser(dataset, kind="sample")
    return can_import(request, dataset), records_url(dataset, definition), chooser
