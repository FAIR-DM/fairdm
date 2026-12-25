"""The JSON-LD writer calls of the JSON-LD writer reference page."""


def write_text(sample, request):
    from fairdm.contrib.formats.writers import jsonld

    return jsonld.write(sample, request)


def kind_functions(project, person, sample, request):
    from fairdm.contrib.formats.writers import jsonld, overview_of

    project_data = jsonld.project_data(project, request)  # a ResearchProject
    person_data = jsonld.contributor_data(person, request)  # a Person
    people = jsonld.people_of([person])
    address = jsonld.address_of(sample, request)
    overview = overview_of(sample, request)
    return project_data, person_data, people, address, overview


def describe_sample(sample, request):
    from fairdm.contrib.formats.writers import overview_of
    from fairdm.contrib.formats.writers.jsonld import JsonLd

    overview = overview_of(sample, request)
    return JsonLd(overview, overview.get_context_data()).describe()["@type"]


def subclassed_description():
    from fairdm.contrib.formats.writers.jsonld import JsonLd

    class SedimentJsonLd(JsonLd):
        def describe(self):
            data = super().describe()
            data["keywords"] = ["sediment core"]
            return data

    return SedimentJsonLd
