"""Saving a loan from the borrow form, and a project field for one person."""


def borrow(request):
    """Save the loan a signed-in person asks for, when the form is valid."""
    from loans.forms import BorrowForm

    form = BorrowForm(request.POST, request=request)
    if form.is_valid():
        loan = form.save(commit=False)
        loan.borrower = request.user
        loan.save()
        return loan


def projects_of(person):
    """Offer the projects of one person, their private ones to them alone."""
    from fairdm.contrib.autocomplete.fields import ProjectMultipleChoiceField

    projects = ProjectMultipleChoiceField(owner=person)
    return projects
