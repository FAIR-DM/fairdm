### Removed

- FairDM no longer sets `USE_L10N`, which Django no longer reads, `WSGI_APPLICATION = None`, which is Django's own default, or `INTERNAL_IPS`, which it built from a DNS lookup at start-up and nothing in FairDM read. A portal that sets any of them keeps its value.
