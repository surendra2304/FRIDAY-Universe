# UTP-164: repaired legacy theme writes

I reproduced two failures against the original FRIDAY theme module: the direct preference writer and the public setter both stored an unsupported Halo value when called by an untyped legacy client. The setter also used to notify subscribers without checking whether the requested theme shipped.

[Review-branch fix](https://github.com/surendra2304/FRIDAY-Universe/commit/ad08c7c539eb8073ed0b3c5a595b83603e0286ea): validate at both write boundaries. A supported ULTRON value still persists and notifies once; invalid strings and non-string runtime inputs cannot persist a deprecated theme. Two new regression cases failed before the fix; both now pass alongside the existing theme unit test. All four resolver/storage scenarios still pass against the patched source. The patch does not add a theme or change the layout.

**Status: component repaired and checked; task not yet fully verified.** The rendered ThemeRoot startup/hydration check has not run. Nothing was merged to main or deployed. The executable task remains UTP-164 in this pool.
