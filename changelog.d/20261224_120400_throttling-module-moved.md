### Removed

- `fairdm.api.throttling` is now `fairdm.throttling`, with the same classes. A portal that lists them in `REST_FRAMEWORK["DEFAULT_THROTTLE_CLASSES"]` changes `fairdm.api.throttling.AnonBurstThrottle` to `fairdm.throttling.AnonBurstThrottle`, and likewise for the other three. `DefaultRateMixin` moved there from `fairdm.contrib.autocomplete.throttling`.
