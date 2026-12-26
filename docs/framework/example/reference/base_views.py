"""The views of the base views reference page."""


def template_view():
    from fairdm.views import FairDMTemplateView

    class LoansHelp(FairDMTemplateView):
        template_name = "loans/help.html"
        page_title = "Borrowing a sample"
        title = "Borrowing a sample"
        description = "How a researcher asks to borrow a sample."

    return LoansHelp


def detail_view():
    from django.shortcuts import get_object_or_404
    from sediments.models import SedimentSample

    from fairdm.views import FairDMDetailView

    class CoreDetail(FairDMDetailView):
        model = SedimentSample

        def get_object(self, queryset=None):
            return get_object_or_404(SedimentSample, core_number=self.kwargs["core"])

    return CoreDetail


def update_view():
    from loans.models import Loan

    from fairdm.views import FairDMUpdateView

    class LoanNote(FairDMUpdateView):
        model = Loan
        fields = ["purpose"]
        success_url = "detail"

    return LoanNote


def delete_view():
    from loans.models import Loan

    from fairdm.views import FairDMDeleteView

    class LoanDelete(FairDMDeleteView):
        model = Loan
        success_url = "list"
        require_confirmation = True

    return LoanDelete


def created_by_view():
    from django.contrib.auth.mixins import LoginRequiredMixin

    from fairdm.core.project.forms import ProjectCreateForm
    from fairdm.core.project.models import Project
    from fairdm.views import FairDMCreateView
    from fairdm.views.mixins import CreatedByUserMixin

    class FieldProjectCreate(LoginRequiredMixin, CreatedByUserMixin, FairDMCreateView):
        model = Project
        form_class = ProjectCreateForm
        template_name = "projects/create.html"

    return FieldProjectCreate


def record_card_list_view():
    from fairdm.core.project.models import Project
    from fairdm.views import FairDMListView
    from fairdm.views.mixins import RecordCardListMixin

    class FieldProjectList(RecordCardListMixin, FairDMListView):
        model = Project
        list_item_template = "projects/project_card.html"

    return FieldProjectList
