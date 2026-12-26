from fairdm.backups.run import run_backup


def back_up_the_database():
    """Write a database backup now, as the weekly task does."""
    run_backup("database")
