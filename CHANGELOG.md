# PSyTricks Change Log

<!-- markdownlint-disable MD024 (no-duplicate-header) -->

## 2.4.2

### 🚑️ Fixed

* **📋 Lists for machines, sessions and access users**:
  `get_machine_status()`, `get_sessions()`, `get_access_users()` and
  `set_access_users()` of `ResTricksWrapper` now always return a list. Before,
  they returned the plain dict if there was exactly one object (e.g. a single
  session) and `None` if there wasn't any.
* **🚨 Server errors returned as data**:
  If the ResTricks server fails processing such a request, a `ValueError`
  stating the server's error message is raised, instead of returning the string
  `ERROR processing request`.

The ResTricks server doesn't have to be updated, the fixes are in the client
only.

## 2.4.1

### 🚑️ Fixed

* **🏢 Citrix site not recorded by the client**:
  The ResTricks server of 2.4.0 reports the site as `SiteUid`, but the client
  was still looking for a `SiteGuid` field, so `ResTricksWrapper.site_guid`
  was always `None`. The client now reads the `SiteUid` field, and the
  attribute is renamed to `site_uid` accordingly (it's not the site's GUID, but
  the UID of its broker service group, see 2.4.0).

## 2.4.0

### ✨ Added

* **🏢 Citrix site in every response**:
  The `Status` object of every JSON response of the ResTricks server now
  contains the `SiteUid` and the `SiteName` of the Citrix site the Delivery
  Controller belongs to (as reported by `Get-BrokerSite`). This allows clients
  to verify which site the data is coming from, e.g. to notice a ResTricks
  server having been switched to the controller of another site. The UID is
  what identifies a site: it's the UID of the site's broker service group
  (`BrokerServiceGroupUid`), created along with the site. The site's actual
  GUID (`SiteGuid` of `Get-ConfigSite`) isn't used, as it would require the
  `Citrix.Configuration.Admin.V2` snap-in, which isn't necessarily installed on
  the host running ResTricks. The name is meant for humans only (a new site may
  well get the same name as the previous one). The site is also shown in the
  server's startup banner.

  **NOTE**: the site is queried once when the server starts, which refuses to
  start if the site can't be determined, e.g. as the controller is
  unreachable.

  On the client side, `ResTricksWrapper` records the site from every response
  in its new `site_guid` and `site_name` attributes, so checking them right
  after a request (e.g. `get_sessions()`) tells which site that request's data
  is coming from. Both are `None` before the first response and whenever a
  response doesn't provide them (e.g. from a server older than 2.4.0, or for a
  `POST` request without a JSON response), so a stale site is never mistaken
  for the current one.

### 🚀 Improved

* **🔌 Concise connection errors**:
  Requests failing due to the ResTricks server being unreachable or not
  answering in time (i.e. a `requests.exceptions.ConnectionError` or
  `requests.exceptions.Timeout`) now raise a
  `psytricks.exceptions.ResTricksConnectionError` with a short
  message stating the request method, the URL and the root cause, e.g.
  `GET request [http://host:8080/GetSessions] failed: ConnectionRefusedError:
  [Errno 111] Connection refused`. The long chain of underlying `requests` /
  `urllib3` exceptions is suppressed from tracebacks, but remains accessible
  through the exception's `original` (and `reason`) attribute.

### 🚑️ Fixed

* **🔀 Inconsistent exception types**:
  `ResTricksWrapper.connect()` raised the built-in `ConnectionError`, whereas
  `send_get_request()` and `send_post_request()` re-raised the unrelated
  `requests.exceptions.ConnectionError`, so callers had to catch both. All of
  them now raise `ResTricksConnectionError` for connection problems, which
  derives from **both** classes - existing `except` clauses for either of them
  keep working. Other exceptions (e.g. `requests.exceptions.MissingSchema` for a
  misconfigured URL) are logged and re-raised unchanged, as before.

## 2.3.0

### ✨ Added

* **🫗 Dump response text to disk**:
  Added the `ResTricksWrapper.dump_responses_to` attribute (and the related
  functionality under the hood) that allows to configure a filesystem path where
  any response's body (or the `requests.Response.text` part to be precise)
  retrieved by a `ResTricksWrapper` instance will also be stored in single files
  (one per response).

🔥 **NOTE** 🔥

This _dumping mode_ is clearly **not intended ⚠️ for production use**!

The main purpose is two-fold:

* 🧑‍💻🐛 Debug problematic responses.
* 🎭📥 Collect responses from a real system to either replay them later or to
  craft mock-data for testing.

## 2.2.0

### 🚑️ Fixed

* 💥 **`KeyError` when decoding JSON**:
  In situations where Citrix reports a state that is not reflected in
  `psytricks.mappings`, decoding of the JSON response failed with a `KeyError`
  in `psytricks.decoder.parse_powershell_json`. This is now fixed by catching 🥅
  any unknown mapping error and replacing it with `undefined-mapping-<index>`,
  where `<index>` is the integer value reported by Citrix that should be added
  to the corresponding mapping dict. This approach ensures that the function
  doesn't fail while still indicating clearly what went wrong.

### ✨ Added

* 🔌📑 **More `PowerState` mappings**:
  The dict `psytricks.mappings.power_state` now contains mappings for index
  numbers `10` (_NotSupported_) and `11` (_VirtualMachineNotFound_) that
  apparently got added in CVAD versions newer than `2203` (note that it's not
  required for the Delivery Controller to have a more recent version for this to
  show up, it is actually sufficient if one of the connected machines is running
  a corresponding VDA version, e.g. `2507`).
* 🏝️ **Lazy connection checking**:
  * The constructor of `psytricks.wrapper.ResTricksWrapper` is now having an
    additional optional parameter `lazy`. If this is set to `True` (default is
    `False`), the initial connection check will not be performed during
    instantiation but is deferred until the connection is actually required.
  * `psytricks.wrapper.ResTricksWrapper.send_get_request` now takes an
    additional optional parameter `auto_conn` (default is `True`) that can be
    used to prevent it from calling `self.connect()`, which is required to avoid
    a recursive loop triggered by the new `lazy` connection approach described
    above.
* 🕵🏼 **Read-only / passive operation**:
  The instance attribute `psytricks.wrapper.ResTricksWrapper.read_only` has been
  added in order to intercept any request that would perform a _state change_ to
  the CVAD platform and turn it into a `WARNING` level log message. This is
  meant for testing applications against a production CVAD or for creating
  _monitoring-only_ tools.
* 👷🚚🌍🎪 **Build and publish releases via GitHub Actions**:
  * Python 🐍 packages 📦 are now built through a GitHub Action workflow.
  * They're automatically [published on 🎪 PyPI][www_pypi_psytricks].
  * Packages 📦 with the Windows service 🏭 are created and attached to the
    assets of their respective GitHub release.
  * New releases will automatically trigger an update to the
    [API docs available at imcf.one][www_apidocs_psytricks].

### 🚀 Improved

* 📝✨ **API documentation**:
  While the exact structure of the data returned by any of the wrapped calls to
  the CVAD infrastructure depends on the behavior of the 👽️ Citrix toolstack,
  the respective methods now describe the expected keys of the delivered dicts
  for CVAD version `2203` in their docstrings, for example
  `psytricks.wrapper.ResTricksWrapper.get_machine_status`.
* 📢📅 **Logging**:
  The `ResTricksService` startup messages now contain more timestamps, to allow
  for identifying the age of an entry in the log files.

[www_pypi_psytricks]: https://pypi.org/project/psytricks/
[www_apidocs_psytricks]: https://imcf.one/apidocs/psytricks/

## 2.1.6

### Fixed

* `Set-AccessUsers()` in `psytricks-lib.ps1` did not work correctly if multiple
  usernames were specified. This is now fixed by force-converting the given
  string into an array, splitting at "`,`" characters. This directly affects the
  functionality for adding / removing multiple users at once via
  `psytricks.wrapper.ResTricksWrapper.set_access_users()` and
  `psytricks.wrapper.PSyTricksWrapper.set_access_users()`.

## 2.1.5

### Changed

* Type hints and docstrings were fixed, some of them were indicating the wrong
  return types.

## 2.1.4

### Changed

* Logging level changes only, reducing messages higher than debug.

## 2.1.3

### Changed

* The version check done when instantiating a `psytricks.wrapper.ResTricksWrapper`
  object now allows for a `PATCH` level mismatch as by definition the API is
  still expected to be fully compatible. It issues a warning-level log message
  to indicate the mismatch though. This allows for easy fixes on the Python
  side of the package without having to re-install / upgrade the server side
  each time. A small fix to respect pre-releases following the semantic
  versioning rules has been added as well.

## 2.1.2

### Changed

* Updated [loguru] dependency to `0.7.0`.

## 2.1.1

No functional / code changes, only lowering minimal Python version to `3.9`.

## 2.1.0

### PowerShell changes

The JSON returned by the `REST` server was completely missing the `Status`
object, this is now fixed. Additionally, that object now also contains a
`Timestamp` property to report (in seconds since the epoch, a.k.a. _Unix time_)
when the response has been generated.

### Added

* The constructor of `psytricks.wrapper.ResTricksWrapper` is now doing a
  connection check to the defined server upon instantiation.
* In addition it was extended by an optional argument `verify` (defaulting to
  `True`) for requesting the server version to be verified against the client
  version.
* If `verify` is set to `True` exceptions will be raised in case the connection
  check fails or if a version mismatch is detected.

### Changed

* In case the core HTTP request (`GET` or `POST`) fails in any of the wrapper
  methods, the corresponding exception is now re-raised to make this visible to
  the calling code. Previously only log messages were generated and the
  exceptions had been silenced explicitly.
* Each HTTP response is now expected to contain a JSON payload. In case the HTTP
  status code is indicating an issue, the `Status` attributes of the returned
  JSON are printed to the log to facilitate debugging.
* The `psytricks.wrapper.ResTricksWrapper.perform_poweraction` method now
  returns the details on the power action status of the given machine.

### Fixed

* Citrix status values and PowerShell timestamps are now properly mapped also in
  `psytricks.wrapper.ResTricksWrapper` methods. Previously this had been the
  case in `psytricks.wrapper.PSyTricksWrapper` methods only.

## 2.0.0

### Common

A `REST` server ([`restricks-server.ps1`][restricks]) written in PowerShell was
added to facilitate and speed up interaction with the CVAD / Citrix toolstack.
See the installation instructions for details on how to use it and please be
aware that this is very much in an infant state 🍼.

NOTE: this is an _alternative_ to the original way of calling PowerShell as a
Python `subprocess` (requiring the Python code to be executed in a user context
that has access to the `Citrix Broker` Snap-In and that has appropriate
permissions configured on the _Delivery Controller_). Wrapping this into a REST
service that is reachable via HTTP allows to run the Python code in a completely
independent context.

### Changed

* 🧨 **BREAKING** 🧨
  * `psytricks.wrapper.PSyTricksWrapper.send_message` is now requiring the
    details (style, title and text) of the message to send directly, unlike
    before where a file was being read. If the file use-case is required again
    it can be simply wrapped around the method call. This change is done to
    keep consistency with the newly introduced `REST` wrapper class (see below).
  * All _action_ methods (requesting data or state changes from Citrix) in
    `psytricks.wrapper.PSyTricksWrapper` have dropped the `kwargs` parameter.
    They were initially implemented to simplify the call from within
    `psytricks.cli.run_cli` but are basically just adding confusion.
  * To accommodate for the above changes the **CLI** command `sendmessage` now
    has two additional command-line options: `--title` (mandatory) to set the
    message title and `--style` (optional) to set the message icon. The
    previously existing `--message` option now expects the body as a string (may
    contain `\n` for linebreaks), not the path to a message file any more.

### Added

* An additional wrapper class `psytricks.wrapper.ResTricksWrapper` 🎪 has been
  added to interface with the newly introduced REST service. Apart from feeling
  much less awkward than the `subprocess` way, this also happens to be orders of
  magnitude faster 🎢🎡.
* Added `psytricks.literals` to improve type checking and documentation.

## 1.1.0

### Added

* Mapping for the `Action` item when requesting a `poweraction` (see
  `psytricks.mappings` for details).

## 1.0.0

### Changed

* 🧨 **BREAKING** 🧨
  * The _PowerShell_ wrapper script parameter `JsonConfig` has been dropped in
    favor of the new `AdminAddress` that gives the address of the Delivery
    Controller to use directly. This is done for two reasons: to be more
    consistent with the original Citrix commands and to get rid of the overhead
    of needing an extra file when it contains only one single setting.
  * To accommodate for this, the `PSyTricksWrapper` constructor changed its
    only parameter from `conffile` to `deliverycontroller`.
  * Along those lines also the CLI tool switched from using the parameter
    `--config` to `--cdc` (short for _Citrix Delivery Controller_).
* When requesting session details (`PSyTricksWrapper.get_sessions`) the
  following properties will now also be reported:
  * `ClientAddress`
  * `ClientName`
  * `ClientPlatform`
  * `ClientProductId`
  * `ClientVersion`
  * `ConnectedViaHostName`

### Added

* Two new arguments for the command line tool:
  * `--version`
  * `--outfile` - to write the results into a file

## 0.1.0

### Added

* Implementation of CLI commands and related wrapper methods (in braces):
  * `getaccess` (`get_access_users()`)
  * `setaccess` (`set_access_users()`)
  * `maintenance` (`set_maintenance()`)
  * `sendmessage` (`send_message()`)
  * `poweraction` (`perform_poweraction()`)

### Changed

* Various `*State` fields reported by Citrix are now being mapped from numerical
  values to their descriptive (_human readable_) names, just as PowerShell does
  it when converting the resulting objects to text (e.g. for console output).
* In case of an error while parsing the JSON returned by the PS1 script the raw
  data is now included in the error message.
* Machine properties now contain the `DNSName` field.
* Session properties now contain the `Uid` field.

## 0.0.3

### Added

* Preliminary implementation of the `disconnect` command.
* Infrastructure for the PowerShell wrapper script for simulating calls to the
  Citrix stack. This is particularly useful for testing (e.g. on Linux) when no
  actual Citrix infrastructure is available.
* Some timing / profiling information is now shown in the debug log.
* Sample JSON data for the `sessions` command.

### Changed

* The _command_ CLI argument is now an option, requiring `--command` to be used.
* The JSON returned by the PowerShell wrapper script now contains two objects
  (`Status` and `Data`), making it possible to return proper exit codes and
  error messages to the calling code.
* Date strings in the JSON formatted by PowerShell 5.1 are now properly parsed
  into Python datetime objects.
* Sample JSON data is now shipped with the module, facilitating debugging and
  testing.

[restricks]: https://github.com/imcf/psytricks/tree/main/src/psytricks/__ps1__
[loguru]: https://github.com/Delgan/loguru
