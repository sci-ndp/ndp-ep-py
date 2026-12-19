# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.12.1] - 2026-12-19

### Fixed
- The package's PyPI page now lists its authors, Raul Bardaji, Saleem Alharir and Yutian Qin, instead of the template placeholder "Your Name" (#1).

## [0.12.0] - 2026-12-19

### Added
- **`delete_dataset(dataset, server="local")`** deletes a dataset and all of its resources, by name or ID (#45). It calls the same Endpoint route as `delete_resource_by_name()`, under a name that says what it does.

### Deprecated
- **`delete_resource_by_id()` and `delete_resource_by_name()`** now raise a `DeprecationWarning` (#45). Despite their names, both have always deleted a whole dataset with all of its resources, because the Endpoint routes they call (`DELETE /resource?resource_id=` and `DELETE /resource/{name}`) delete datasets. They keep working; use `delete_dataset()` instead. Their docstrings now say they delete a dataset, and their errors say "Error deleting dataset" instead of "Error deleting resource".

### Fixed
- **`delete_resource(resource_id)` never deleted the resource** (#45). It called `DELETE /resource/{resource_id}`, which the Endpoint API serves as "delete the dataset with this name". A resource ID is not a dataset name, so the call answered "not found" and left the resource in place; a resource ID that happened to match a dataset name would have deleted that dataset. The method now reads the resource to find its dataset and deletes it through `DELETE /dataset/{dataset_id}/resource/{resource_id}`, which removes only that resource. It now makes two requests instead of one.
- The README and the tutorials that deleted datasets with `delete_resource_by_name()` now use `delete_dataset()`.

## [0.11.0] - 2026-12-14

### Removed
- **Username and password sign-in.** `APIClient` no longer takes `username` and `password`, and `get_token()` is gone: pass `token=` instead, your NDP access token from your user section on nationaldataplatform.org. NDP users sign in through CILogon and have no password of their own, and the Endpoint API removed `POST /user/login`, which `get_token()` posted the credentials to, so password sign-in no longer worked against any Endpoint. Code that still passes `username=` or `password=` now fails with a `TypeError`.
- **Python 3.8 and 3.9.** ndp-ep now requires Python 3.10 or newer. Both versions are past end of life, and GitHub's current Ubuntu runners no longer provide them, so CI could no longer test them. CI now tests Python 3.10 to 3.14.

## [0.10.0] - 2026-10-28

### Added
- `setup_rexec_environment(..., force_reinstall=False)` replaces a running remote execution server whose requirements differ from the ones requested. Without it, the deployment API refuses such a request with a 409 conflict; with `force_reinstall=True` the existing server is torn down and redeployed, interrupting any job it is running. Calls that leave it unset behave as before.

### Changed
- The `rexec` extra now requires `scidx-rexec>=0.1.0`, the first release whose `remote_func.set_environment` accepts `force_reinstall`.

## [0.9.0] - 2026-10-05

### Added
- **Direct access to Pelican federation objects, with the Endpoint out of the data path.** `pelican_read` returns an object's bytes in the caller's process and `pelican_fetch` writes it to disk, both reached through `pelicanfs` rather than proxied by the Endpoint, so the data moves from the origin to whoever asked for it. `pelican_list` enumerates the objects in a namespace. Available through the new `pelican` extra: `pip install "ndp-ep[pelican]"`.
- **Subscriptions to a Pelican namespace's file events.** `subscribe_pelican` opens a subscription over the event protocol and yields events as they arrive, each carrying a reference that `pelican_read` or `pelican_fetch` can act on directly — which is the point of the pair: an event tells you what changed, and the reference lets you go and get it without a round trip through the Endpoint. The subscription exposes `wait_until_connected`, `events`, `status` and `close`, and one queue is kept per client id, so an id must not be shared between readers.
- `terminate_rexec_environment(token=None, *, api_path="/rexec")` - Terminate (delete) the caller's remote execution server via the deployment API's `/terminate` endpoint

### Changed
- **The Pelican events tutorial now leads with reading and downloading rather than with plotting.** The notebook opened on a plotting loop and left `pelican_read` and `pelican_fetch` to a closing section about browsing without a subscription, which inverted the story it exists to tell: the library's contribution is that an event hands you a reference you can act on directly, with the Endpoint out of the data path, and drawing a chart is only one thing a reader might then do. The order is now subscribe, inspect an event, read its object into memory, fetch it to disk — each driven by a reference taken from a real event — followed by an explicit divider marking where the library ends and a user's own workflow begins. The plotting example lives after that divider, and the namespace listing has moved below reading, since `pelican_list` is a secondary capability rather than the way into it.

### Fixed
- **The Pelican events tutorial now matches what the event server actually does.** A newly connected subscriber receives nothing for the first few minutes — measured runs waited between two and four — after which the server delivers its queued events in a burst. The notebook assumed events would start arriving immediately, so the cell that reads the raw events bounded its wait at 120 seconds — below that startup delay — and ended having printed nothing, which read as a failure rather than a timeout. Both event loops now wait on a single `EVENT_TIMEOUT` that comfortably exceeds the delay, and the surrounding text describes the burst behaviour. The plotting loop, which previously iterated the subscription with no bound at all and could block indefinitely, is now bounded too.
- **The tutorial no longer presents the end of a `pelican_list` result as the newest data.** The listing is lexicographic, not chronological — `AGMT.CI.LY_.20_c100.csv` sorts before `AGMT.CI.LY_.20_c99.csv` — so `objects[-1]` returned an old object that never changes. The browsing cells now name the object they use explicitly, and the text points to an event's `url` as the way to reach the most recent object.
- Corrected the claim that a new subscriber never receives anything predating its connection: the first burst can include objects written shortly before it subscribed.
- **The events tutorial no longer dies when an event points at an object that has already been deleted.** The demo namespace is a rolling window of 100 objects, roughly the last hour and forty minutes, so a sufficiently stale event names a file the origin will no longer serve — it answers with a `Content-Length` and then zero bytes, which surfaced as an unhandled `ValueError` that stopped the notebook on its first event. The plotting loop now reports and skips such an object instead of failing. The tutorial also stopped shipping `CLIENT_ID = "my-client"`: because the event server keeps one queue per client id, every reader running the notebook unmodified shared a single queue and inherited its accumulated backlog, which is what produced events that stale. The id is now derived from the local username, and the notebook explains the window and the queue.
- **The event store's home-expansion test no longer fails on Windows.** It pointed `HOME` at a temporary directory and expected `~` to expand under it, which holds on Linux and macOS but not on Windows: `ntpath.expanduser` never reads `HOME`, consulting `USERPROFILE` and then `HOMEDRIVE`/`HOMEPATH` instead. The expansion therefore escaped the temporary directory, the assertion failed, and `EventStore` created its database inside the developer's real `~/.ndp_ep` — the default production location for a subscription's store. CI runs on Linux and never saw it, so the suite was permanently red for anyone working on Windows. The test now sets the variable each platform's `expanduser` actually reads. `EventStore` is unchanged: `Path.expanduser()` was already giving each platform its own notion of home.

## [0.8.1] - 2026-08-12

### Fixed
- **Username/password login now reaches the Endpoint.** `get_token()` posted the credentials to `{base_url}/token`, but the Endpoint API exposes login as `POST /user/login` and reads a JSON body, not a form-encoded one. Against a real Endpoint this returned a 404 and no token, so every authenticated call that followed failed. The client now posts a JSON body to `/user/login`; the access token is still read from `access_token`.

## [0.8.0] - 2026-04-11

### Changed
- Version check no longer emits a `UserWarning` when the `/status/` endpoint does not return version information. Instead, an informational message is logged via Python's `logging` module, reducing noise for users whose API server does not yet expose version data.

### Fixed
- Handle `None` response from `set_environment` method

## [0.6.0] - 2026-01-10

### Added
- Remote execution (rexec) support using scidx-rexec
  - `setup_rexec_environment(requirements, token)` - Provision remote execution environments
  - `remote_func` decorator re-exported from scidx-rexec
- Optional dependency `[rexec]` for remote execution features
- PyJWT dependency for token handling

## [0.5.0] - 2025-12-22

### Fixed
- `_check_api_version()` now uses authenticated session for API version check
- Fixes compatibility with API deployments that require authentication for `/status/` endpoint

## [0.4.0] - 2025-12-08

### Added
- Resource operations by ID without requiring dataset_id:
  - `get_resource(resource_id)` - GET /resource/{id}
  - `patch_resource(resource_id, ...)` - PATCH /resource/{id}
  - `delete_resource(resource_id)` - DELETE /resource/{id}
  - `search_resources(q, name, url, format, ...)` - GET /resources/search
- Resource Management tutorial (`docs/source/tutorials/resource_management.ipynb`)

### Features
- Search resources by query, name, url, format, or description
- Pagination support with limit/offset for resource search
- Results include parent dataset context (dataset_id, dataset_name, dataset_title)

## [0.3.0] - 2025-12-01

### Added
- Pelican Federation methods for browsing and downloading from external federations:
  - `list_federations()` - GET /pelican/federations
  - `browse_pelican(path, federation, detail)` - GET /pelican/browse
  - `get_pelican_info(path, federation)` - GET /pelican/info
  - `download_pelican(path, federation, stream)` - GET /pelican/download
  - `import_pelican_metadata(pelican_url, package_id, ...)` - POST /pelican/import-metadata
- Pelican Federation tutorial (`docs/source/tutorials/pelican_federation.ipynb`)

### Fixed
- `create_bucket()` now uses correct API field name (`name` instead of `bucket_name`)

## [0.1.0] - 2025-07-03

### Added
- Initial release of ndp-ep Python client library
- Complete API coverage for all NDP EP endpoints
- Authentication support (token-based and username/password)
- Organization management (create, list, delete)
- Resource registration for multiple types:
  - Kafka topics
  - S3 resources  
  - URL resources
  - Services
  - General datasets
- Resource update functionality (PUT and PATCH operations)
- Resource deletion (by ID and name)
- Search functionality (simple and advanced)
- System information retrieval:
  - System status and health checks
  - System metrics
  - Kafka connection details
  - Jupyter connection details
- Comprehensive error handling with meaningful error messages
- Type hints throughout the codebase
- Extensive test suite with 89% code coverage
- CI/CD pipeline with GitHub Actions
- Automatic PyPI publishing on main branch
- Complete documentation and examples

### Technical Details
- Python 3.8+ support
- Built with requests library for HTTP operations
- Follows PEP 8 coding standards
- Modular architecture with mixin classes
- Comprehensive error handling and validation
- Mock-based testing with requests-mock
- Coverage reporting with pytest-cov
- Code formatting with black
- Linting with flake8
- Type checking with mypy

### API Endpoints Covered
- `/token` - Authentication
- `/organization` - Organization management
- `/kafka` - Kafka topic management
- `/s3` - S3 resource management
- `/url` - URL resource management
- `/services` - Service registration
- `/dataset` - General dataset management
- `/search` - Search functionality
- `/status/*` - System information
- `/resource` - Resource deletion

### Dependencies
- requests >= 2.25.0
- urllib3 >= 1.26.0

### Development Dependencies
- pytest >= 7.0.0
- pytest-cov >= 4.0.0
- pytest-mock >= 3.10.0
- requests-mock >= 1.9.0
- black >= 22.0.0
- flake8 >= 5.0.0
- mypy >= 1.0.0
- twine >= 4.0.0
- build >= 0.10.0
