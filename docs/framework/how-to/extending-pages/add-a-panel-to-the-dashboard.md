# Add a panel to the dashboard

The page a signed-in person lands on at `/` is a wide column of their work and a side column of the community. Every place on it is a template block of its own, and most are empty. You add a panel of your own when the portal has something to tell its people that FairDM's panels do not, such as a call for contributions or the deadline for a funder's report. You can also keep a FairDM panel and add around it, replace it or take it away.

## Before you start

You need a templates directory in one of your portal's apps. The places and their order are listed in [Dashboard page](../../reference/site-pages-and-appearance/dashboard-page.md#places).

## Steps

1. Create `templates/fairdm/dashboard.html` in your portal. Your template is found before FairDM's, because a portal's apps are listed ahead of FairDM's ([ADR 0004](../../../adr/0004-portal-apps-precede-framework-apps.md)). A portal has one such file, so the blocks you fill in the steps below all go into it.

2. Extend FairDM's template.

   ```django
   {# templates/fairdm/dashboard.html #}
   {% extends "fairdm/dashboard.html" %}
   {% load i18n %}
   ```

3. To fill an empty place, fill its block. This puts a panel at the top of the wide column.

   ```django
   {% block dashboard.getting_started %}
     <c-overview.panel title="{% translate 'Call for contributions' %}" data-card="call">
       <p>{% translate 'Send us your 2026 field season by 31 March.' %}</p>
     </c-overview.panel>
   {% endblock dashboard.getting_started %}
   ```

   Give your panel a `data-card` of its own, so that tests and scripts can find it.

4. To keep a FairDM panel and add beside it, fill its block with `{{ block.super }}`. Content before `{{ block.super }}` draws above the panel, and content after it draws below.

   ```django
   {% block dashboard.work %}
     {{ block.super }}
     <c-overview.panel title="{% translate 'Reports due' %}" data-card="reports">
       <p>{% translate 'The annual report is due on 30 June.' %}</p>
     </c-overview.panel>
   {% endblock dashboard.work %}
   ```

5. To replace a panel, fill its block without `{{ block.super }}`. This swaps the tools panel in the side column for your own.

   ```django
   {% block dashboard.tools %}
     <c-overview.panel title="{% translate 'Help' %}" side data-card="help">
       <p><a href="https://example.org/help">{% translate 'Ask the data team' %}</a></p>
     </c-overview.panel>
   {% endblock dashboard.tools %}
   ```

   Pass `side` to `c-overview.panel` for a panel in the side column.

6. To change what a person is told about setting up their profile, fill `dashboard.setting_up`. The place sits before both columns and holds one element, so put anything you keep beside the panel inside one element of your own.

   ```django
   {% block dashboard.setting_up %}
     <div data-card="welcome-note">
       <p>{% translate 'Add your ORCID so your data is credited to you.' %}</p>
       {{ block.super }}
     </div>
   {% endblock dashboard.setting_up %}
   ```

   Leave the block empty to remove the panel. Without a wrapper of your own, two elements in the place would each take a grid cell of the page's body and lay out badly.

7. To take a panel away, fill its block with nothing.

   ```django
   {% block dashboard.organizations %}{% endblock dashboard.organizations %}
   ```

8. Sign in and open `/`.

## Show data in a panel

A panel can read anything the template's context holds. To give it data of your own, subclass the home view, add a key to `dash` in `get_dashboard_context` and route `/` to your view.

1. Override the method and call the parent first.

   ```python
   # portal/views.py
   from fairdm.views.generic import FairDMHomeView

   from portal.models import Deadline


   class HomeView(FairDMHomeView):
       def get_dashboard_context(self, context):
           context = super().get_dashboard_context(context)
           context["dash"]["deadlines"] = self.get_deadlines()
           return context

       def get_deadlines(self):
           return Deadline.objects.filter(person=self.request.user)[:5]
   ```

2. Route `/` to your view ahead of FairDM's URLs.

   ```python
   # config/urls.py
   from django.urls import include, path

   from portal.views import HomeView

   urlpatterns = [
       path("", HomeView.as_view(), name="home"),
       path("", include("fairdm.conf.urls")),
   ]
   ```

3. Read the key in your block.

   ```django
   {% block dashboard.pick_up %}
     <c-overview.panel title="{% translate 'Your deadlines' %}" data-card="deadlines">
       <ul>
         {% for deadline in dash.deadlines %}
           <li>{{ deadline.title }}</li>
         {% endfor %}
       </ul>
     </c-overview.panel>
   {% endblock dashboard.pick_up %}
   ```

## The result

Your panel appears in the place you filled. A block filled without `{{ block.super }}` replaces FairDM's panel instead of adding to it, and a block with nothing in it leaves no gap or wrapper behind. The keys of `dash` and the methods that fill them are listed in [Dashboard page](../../reference/site-pages-and-appearance/dashboard-page.md#fairdmhomeview). To add a section to the page a visitor sees instead, see [How to add a section to the home page](../../../portal-developers/how-to/look-and-content/add-a-section-to-the-home-page.md).
