from fairdm.registry import Authority, Citation, ModelMetadata

SEDIMENT_METADATA = ModelMetadata(
    description="A slice of a sediment core, cut at a recorded depth.",
    authority=Authority(
        name="Sediment Core Working Group",
        short_name="SCWG",
        website="https://cores.example.org",
    ),
    citation=Citation(
        text="Sediment Core Working Group (2026). Core sampling protocol.",
        doi="10.1234/cores",
    ),
    keywords=["sediment", "core", "stratigraphy"],
    repository_url="https://github.com/example/sediment-cores",
    maintainer="Ada Byron",
    maintainer_email="maintainer@example.org",
)
