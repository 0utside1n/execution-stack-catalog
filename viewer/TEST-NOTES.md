# Viewer validation and limitations

Earlier private validation of the draft viewer used synthetic data and actual browser controls and downloads, including a 454-entry catalog. These were not public-site tests. The previous implementation limits migration lineage to four transitions; save a normal reviewed draft before another migration. Long mobile forms may require scrolling back to the catalog. A real-phone, screen-reader and cross-browser acceptance test is not claimed.

The source candidate has received metadata and documentation cleanup and a clearer migration-limit message. Re-run browser acceptance on the exact final static build before claiming release readiness. The viewer records choices, not installation, authorization, pricing entitlement or tested deployments.
