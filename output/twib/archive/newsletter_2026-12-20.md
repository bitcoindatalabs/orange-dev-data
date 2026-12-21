# 📰 This Week in Bitcoin (2026-12-14 to 2026-12-20)

## 📌 The TL;DR
- Accelerating preparations for post-quantum cryptography through active discussions on migration-safety envelopes (MSE-1), P2QOP hybrid outputs, stateful signing (SHRINCS), and the urgency of moving away from secp256k1.
- Hardening codebase robustness and resource management via aggressive compiler enforcement (treating IWYU warnings as errors), improved peer-connection DoS mitigations, and modernized wallet architecture using RAII and `util::Expected`.

## 🚢 Core Code (Merged This Week)
The most critical pull requests merged into Bitcoin Core, ordered by community review activity.

#### [#36204: http: disconnect clients that never finish a request](https://github.com/bitcoin/bitcoin/pull/36204)
**Author:** [@janb84](https://github.com/janb84) | **[Security & Consensus]** *(Activity: 19 review events)*
> This PR introduces a mechanism to disconnect HTTP clients that never finish sending a request. It protects the node against slow-loris style denial-of-service attacks.

**Technical Details:** The HTTP server implementation is updated to track connection progress and enforce timeouts on incoming requests that stall indefinitely or send data too slowly. If a client fails to complete its HTTP request header or payload transmission within a designated window, the connection is forcefully terminated. This prevents resource exhaustion and connection pool starvation caused by malicious or malfunctioning clients.

#### [#37017: wallet: Use `util::Expected` for fee bumping methods](https://github.com/bitcoin/bitcoin/pull/37017)
**Author:** [@rustaceanrob](https://github.com/rustaceanrob) | **[Wallet & User Tools]** *(Activity: 19 review events)*
> Refactors wallet fee bumping methods to use `util::Expected` for improved error handling. This enhances code safety and provides clearer error propagation during fee adjustment operations.

**Technical Details:** The fee bumping logic is updated to leverage the `util::Expected` monad pattern instead of legacy error-reporting mechanisms like status enums or exceptions. This enforces explicit handling of expected failures and unexpected errors across methods like `bumpfee` and `psbtbumpfee`. The architectural change reduces boilerplate error-checking code and improves type safety throughout the wallet subsystem.

#### [#33033: wallet, sqlite: Encapsulate SQLite statements in a RAII class](https://github.com/bitcoin/bitcoin/pull/33033)
**Author:** [@achow101](https://github.com/achow101) | **[Maintenance & Tech Debt]** *(Activity: 17 review events)*
> This PR refactors the wallet's SQLite interaction by encapsulating SQL statements within a RAII (Resource Acquisition Is Initialization) class. This ensures proper resource management and prevents potential database leaks, improving the reliability and stability of the wallet's database operations.

**Technical Details:** The RAII principle in C++ ties resource management to object lifetimes. This PR introduces a RAII wrapper class for SQLite prepared statements, ensuring that `sqlite3_finalize` is automatically called when the object goes out of scope, even if exceptions occur. This pattern prevents resource leaks, simplifies error handling by guaranteeing resource release, and makes the SQLite interaction code safer and more robust throughout the wallet's database layer by centralizing cleanup logic.

#### [#36906: Detect transaction problems early during deserialization](https://github.com/bitcoin/bitcoin/pull/36906)
**Author:** [@sipa](https://github.com/sipa) | **[Performance & Optimization]** *(Activity: 14 review events)*
> This PR improves transaction deserialization by identifying malformed or problematic transactions earlier in the parsing pipeline. This prevents wasted resources on invalid data.

**Technical Details:** Previously, certain structural transaction anomalies were only caught deep within validation logic after full stream traversal and preliminary parsing had completed. This optimization shifts validation checks earlier into the deserialization routine, enabling the node to reject malformed payloads rapidly. This mitigates potential CPU exhaustion vectors tied to processing structured junk data.

#### [#35442: wallet, test, doc: follow-up to PR  35433](https://github.com/bitcoin/bitcoin/pull/35442)
**Author:** [@rkrux](https://github.com/rkrux) | **[Maintenance & Tech Debt]** *(Activity: 14 review events)*
> This PR updates functional tests by removing a deprecated constant related to BIP125 RBF (Replace-by-Fee) sequence numbers. This ensures tests reflect current transaction behavior and removes reliance on outdated or misleading values.

**Technical Details:** The `MAX_BIP125_RBF_SEQUENCE` constant was previously used in functional tests but was technically incorrect as RBF is signaled by any sequence number less than `0xfffffffe`. This commit replaces instances of this constant with `0xfffffffd` or other appropriate values, aligning tests with the actual BIP125 specification. This cleanup improves test accuracy and removes a misleading constant from the codebase.

#### [#36794: test: make script_combineSigs and spends_witness_prog cases independent](https://github.com/bitcoin/bitcoin/pull/36794)
**Author:** [@alexanderwiederin](https://github.com/alexanderwiederin) | **[Maintenance & Tech Debt]** *(Activity: 12 review events)*
> This PR makes the script_combineSigs and spends_witness_prog test cases independent. It prevents state leakage and flakiness between test executions.

**Technical Details:** The unit test structure for script combination and witness program spending is updated to isolate global state and execution dependencies. By ensuring that each test case initializes and cleans up its own mock transaction and script evaluation contexts, inter-test interference is eliminated. This improves test reliability and allows for safe parallel execution of these test units.

#### [#37256: build: Drop LSArchitecturePriority from Apple plist](https://github.com/bitcoin/bitcoin/pull/37256)
**Author:** [@maflcko](https://github.com/maflcko) | **[Maintenance & Tech Debt]** *(Activity: 8 review events)*
> Removes the deprecated `LSArchitecturePriority` key from the Apple property list (plist) bundle. This aligns the macOS build process with modern Apple platform requirements.

**Technical Details:** Apple has deprecated and phased out the use of `LSArchitecturePriority` in application bundle Info.plist files. This PR drops the key entirely from the macOS packaging scripts and plist templates used in the Bitcoin Core build system. It avoids build warnings and ensures continued compliance with modern macOS code-signing and packaging guidelines.

#### [#36852: test: split `CreateNewBlock_validity` into independent test cases](https://github.com/bitcoin/bitcoin/pull/36852)
**Author:** [@yuvicc](https://github.com/yuvicc) | **[Maintenance & Tech Debt]** *(Activity: 8 review events)*
> Refactors the `CreateNewBlock_validity` test by splitting a monolithic test case into independent units. This improves test isolation and error reporting.

**Technical Details:** The monolithic `CreateNewBlock_validity` test function is broken down into granular, independent test cases within the Bitcoin Core unit testing framework. This architectural refactor prevents cascading test failures, where a single assertion failure obscures subsequent checks. It enhances diagnostic clarity when evaluating block template generation logic against validation rules.

#### [#37206: test: cover peer punishments for headers of invalidated blocks](https://github.com/bitcoin/bitcoin/pull/37206)
**Author:** [@danielabrozzoni](https://github.com/danielabrozzoni) | **[Maintenance & Tech Debt]** *(Activity: 8 review events)*
> This test PR adds coverage for peer punishments when invalid block headers are received. It ensures nodes correctly penalize misbehaving peers.

**Technical Details:** A functional test is introduced to verify that the P2P networking layer properly assigns score penalties and eventually disconnects peers that transmit headers for invalidated blocks. The test simulates a peer feeding malicious or historically invalidated header chains and asserts that the node's ban-score metrics update as expected. This validates the robustness of consensus enforcement at the networking boundary.

#### [#36844: iwyu: Fix warnings in more modules in `src/` and treat them as errors](https://github.com/bitcoin/bitcoin/pull/36844)
**Author:** [@hebasto](https://github.com/hebasto) | **[Maintenance & Tech Debt]** *(Activity: 8 review events)*
> This PR expands include-what-you-use (IWYU) enforcement to additional modules across the `src/` directory. It treats these warnings as build errors to continuously improve codebase maintainability.

**Technical Details:** Building upon previous incremental IWYU cleanups, this patch resolves header inclusion warnings in several more core modules and flips the configuration switch to treat those warnings as fatal build errors. This requires adjusting multiple source and header files to explicitly include necessary dependencies rather than relying on indirect inclusions. The architectural benefit is reduced compilation times and better modular encapsulation across the codebase.

#### [#37057: test: Set default --catch_system_error=no at build time](https://github.com/bitcoin/bitcoin/pull/37057)
**Author:** [@maflcko](https://github.com/maflcko) | **[Maintenance & Tech Debt]** *(Activity: 7 review events)*
> Configures the Boost test framework to disable system error catching by default at build time. This ensures cleaner test execution and prevents masked errors during CI runs.

**Technical Details:** The build system configuration is updated to pass `--catch_system_error=no` as a default parameter for Boost.Test instances. By disabling Boost's built-in signal handlers for system exceptions (like segmentation faults or aborts), core dumps are allowed to generate natively when tests crash. This simplifies debugging and trace analysis for developers and CI infrastructure by avoiding signal interception.

#### [#37036: ipc: Stop logging IPC request and response values](https://github.com/bitcoin/bitcoin/pull/37036)
**Author:** [@ryanofsky](https://github.com/ryanofsky) | **[Maintenance & Tech Debt]** *(Activity: 7 review events)*
> This PR stops logging sensitive IPC request and response values to prevent log pollution and potential information leaks. It improves the security hygiene of internal process communication.

**Technical Details:** The Inter-Process Communication (IPC) layer logging facilities are modified to omit payload values from log entries when dispatching requests and responses. Previously, verbose tracing could dump internal data structures to disk or console. By removing these detailed payload dumps, the PR reduces log file sizes and mitigates potential security risks associated with logging sensitive node runtime data.

#### [#37055: refactor: drop format calls on strings without arguments](https://github.com/bitcoin/bitcoin/pull/37055)
**Author:** [@fanquake](https://github.com/fanquake) | **[Maintenance & Tech Debt]** *(Activity: 6 review events)*
> This PR drops unnecessary format calls on strings that lack arguments. It cleans up code formatting practices and slightly reduces runtime overhead.

**Technical Details:** The patch identifies instances where string formatting utilities (such as tfm::format or standard formatting helpers) are invoked on literal strings without accompanying substitution arguments. These redundant calls are replaced with direct string passing. This removes unnecessary parsing overhead during string construction and improves code clarity.

#### [#36268: refactor: prune unused semi-colons](https://github.com/bitcoin/bitcoin/pull/36268)
**Author:** [@fanquake](https://github.com/fanquake) | **[Maintenance & Tech Debt]** *(Activity: 5 review events)*
> This PR cleans up the codebase by removing unused semi-colons. It is a pure refactoring change that improves code hygiene.

**Technical Details:** The refactoring pass identifies and eliminates redundant semi-colons across various C++ source files where they serve no syntactic purpose. Static analysis and compiler warnings guide the cleanup to ensure no semantic changes are introduced. This reduces minor noise in git diffs and adheres strictly to modern C++ coding style guidelines.

#### [#37029: merkleblock: clear stale match indexes](https://github.com/bitcoin/bitcoin/pull/37029)
**Author:** [@l0rinc](https://github.com/l0rinc) | **[Maintenance & Tech Debt]** *(Activity: 4 review events)*
> Clears stale match indexes within the merkleblock subsystem to prevent memory leaks and inconsistent states. This ensures efficient state management during block filtering.

**Technical Details:** The merkleblock generation and processing logic is modified to explicitly clear stale or leftover match indexes during reset operations. Previously, residual index state could persist across multiple partial merkle tree constructions, leading to invalid assumptions or memory bloat. This cleanup guarantees that transaction matching structures are deterministically initialized and freed.

#### [#37277: tracing: report ConnectBlock benchmark time in milliseconds](https://github.com/bitcoin/bitcoin/pull/37277)
**Author:** [@l0rinc](https://github.com/l0rinc) | **[Maintenance & Tech Debt]** *(Activity: 4 review events)*
> This PR updates tracing to report the ConnectBlock benchmark time in milliseconds instead of microseconds. It improves readability and consistency for developers monitoring block connection performance.

**Technical Details:** The change targets the tracing subsystem by modifying the time unit scale reported during the ConnectBlock benchmark phase. By converting the underlying measurement values to milliseconds, it aligns metric outputs with standard dashboard expectations. This aids developers in diagnosing performance bottlenecks during block processing without altering consensus or internal validation logic.

#### [#37270: test: fix intermittent private key check in wallet_listdescriptors.py](https://github.com/bitcoin/bitcoin/pull/37270)
**Author:** [@Eunovo](https://github.com/Eunovo) | **[Maintenance & Tech Debt]** *(Activity: 4 review events)*
> Fixes an intermittent test failure in the wallet descriptor functional test suite. It stabilizes CI pipelines by resolving race conditions in private key checks.

**Technical Details:** The Python-based functional test `wallet_listdescriptors.py` is updated to eliminate timing-dependent assertions regarding private key output states. By refining synchronization points and wallet loading checks between RPC calls, the test no. longer sporadically fails under heavy CI load. This improves overall test suite reliability without altering production wallet code.

#### [#37269: depends: map SDK path out of macOS build outputs](https://github.com/bitcoin/bitcoin/pull/37269)
**Author:** [@fanquake](https://github.com/fanquake) | **[Maintenance & Tech Debt]** *(Activity: 4 review events)*
> This PR maps the SDK path out of macOS build outputs to improve reproducibility. It ensures that host-specific file system paths do not leak into final build artifacts.

**Technical Details:** The build system configuration for macOS targets is adjusted to sanitize paths referencing the local SDK directory during compilation. By remapping or stripping these absolute paths from the compiler flags and output binaries, deterministic build guarantees are strengthened. This is crucial for verifying that officially distributed binaries match locally compiled artifacts.

#### [#37211: depends: Specify types of path-like CMake variables on command line](https://github.com/bitcoin/bitcoin/pull/37211)
**Author:** [@hebasto](https://github.com/hebasto) | **[Maintenance & Tech Debt]** *(Activity: 4 review events)*
> This PR explicitly specifies the types of path-like CMake variables on the command line. It prevents configuration ambiguity across different build environments.

**Technical Details:** The build system invocation scripts are updated to pass explicit type definitions for path-related variables when invoking CMake. By enforcing strict type typing (e.g., FILEPATH or PATH) during command-line configuration, the build process avoids implicit type coercion bugs that can occur across varying CMake versions or host environments. This ensures more robust and predictable cross-compilation setups.

#### [#37227: test: Rework temp run dir structure](https://github.com/bitcoin/bitcoin/pull/37227)
**Author:** [@maflcko](https://github.com/maflcko) | **[Maintenance & Tech Debt]** *(Activity: 4 review events)*
> This PR reorganizes the temporary directory structure used during testing. It improves test isolation and tidiness.

**Technical Details:** The test framework's temporary run directory initialization and cleanup routines are refactored to use a more logical and robust layout. This change helps prevent file path collision issues between concurrent tests and makes debugging test failures easier by structuring artifacts more predictably. It touches Python and/or C++ test harness components responsible for setting up `TEST_DIR` environments.

#### [#37224: [32.x] v32.2 Final](https://github.com/bitcoin/bitcoin/pull/37224)
**Author:** [@fanquake](https://github.com/fanquake) | **[Maintenance & Tech Debt]** *(Activity: 3 review events)*
> Administrative release PR finalizing version 32.2 for the 32.x maintenance branch. It locks down the codebase for the specific release tag.

**Technical Details:** This is a maintenance branch release PR that updates version strings, documentation, and metadata files to officially designate the v32.2 release. It contains no functional code changes to consensus, networking, or wallet subsystems. It serves purely as an administrative checkpoint for maintainers tagging the release binaries.

#### [#37159: test: Check negative ping rtt](https://github.com/bitcoin/bitcoin/pull/37159)
**Author:** [@maflcko](https://github.com/maflcko) | **[Maintenance & Tech Debt]** *(Activity: 3 review events)*
> This PR adds a test case to verify the handling of negative ping round-trip times (RTT). It ensures robustness in peer-to-peer connection metric calculations.

**Technical Details:** A new functional or unit test is introduced to check how node networking logic handles anomalous or negative ping RTT values from peers. This protects against potential underflow issues or unexpected behavior in network latency statistics and peer scoring mechanisms. It validates edge-case handling in the P2P networking subsystem.

#### [#37217: depends: capnp 1.6.1](https://github.com/bitcoin/bitcoin/pull/37217)
**Author:** [@fanquake](https://github.com/fanquake) | **[Maintenance & Tech Debt]** *(Activity: 3 review events)*
> This PR updates the capnp dependency to version 1.6.1. It ensures Bitcoin Core builds against the latest upstream Cap'n Proto release.

**Technical Details:** The depends package definition for Cap'n Proto (`capnp`) is bumped to version 1.6.1. This involves updating the tarball URL, checksums, and any necessary patch files to ensure cross-compilation compatibility across supported platforms. It keeps the Inter-Process Communication (IPC) dependency stack up to date with bug fixes and improvements from upstream.

#### [#37244: [31.x] v31.4 Final](https://github.com/bitcoin/bitcoin/pull/37244)
**Author:** [@fanquake](https://github.com/fanquake) | **[Maintenance & Tech Debt]** *(Activity: 2 review events)*
> Administrative release PR finalizing version 31.4 for the 31.x maintenance branch. It tags and prepares the codebase for deployment.

**Technical Details:** This PR handles the version bump and metadata updates required to finalize the v31.4 point release on the 31.x maintenance branch. It executes routine release engineering tasks without modifying core consensus, cryptographic, or operational logic. All changes are strictly isolated to version constants and release notes.

#### [#37248: iwyu: Fix warnings in `src/policy` and treat such warnings as errors](https://github.com/bitcoin/bitcoin/pull/37248)
**Author:** [@hebasto](https://github.com/hebasto) | **[Maintenance & Tech Debt]** *(Activity: 2 review events)*
> Enforces Include-What-You-Use (IWYU) standards across policy source files by treating header warnings as compilation errors. This improves code hygiene and modularity.

**Technical Details:** The IWYU static analysis configuration for `src/policy` is updated to elevate warnings to hard errors. Necessary header inclusions are added, and extraneous forward declarations or unused headers are cleaned up. This prevents header bloat, reduces compilation times, and enforces strict modular dependency rules across policy-related components.

#### [#37260: depends: Update Qt to 6.8.6](https://github.com/bitcoin/bitcoin/pull/37260)
**Author:** [@hebasto](https://github.com/hebasto) | **[Maintenance & Tech Debt]** *(Activity: 2 review events)*
> This pull request updates the Qt dependency package to version 6.8.6. It ensures Bitcoin Core builds against the latest bug fixes and improvements provided by the Qt framework.

**Technical Details:** The dependency management configuration is updated to fetch and build Qt 6.8.6. This involves modifying the package manifest and checksum verification scripts within the depends system. The upgrade brings upstream stability patches and compatibility updates for graphical interfaces across supported operating systems.

#### [#37247: test: refactor: Use single node in wallet_resendwallettransactions.py](https://github.com/bitcoin/bitcoin/pull/37247)
**Author:** [@maflcko](https://github.com/maflcko) | **[Maintenance & Tech Debt]** *(Activity: 2 review events)*
> This test refactoring updates wallet_resendwallettransactions.py to use a single node. It simplifies the test setup and reduces execution overhead.

**Technical Details:** The functional test script wallet_resendwallettransactions.py is refactored to eliminate the spawning and coordination of multiple test nodes where a single node suffices. The test logic is adjusted to simulate transaction rebroadcasting behaviors within this simplified topology. This enhances test execution speed and reduces fragility in resource-constrained CI environments.

#### [#37240: iwyu: Fix warnings in `src/policy/fees` and treat them as errors](https://github.com/bitcoin/bitcoin/pull/37240)
**Author:** [@hebasto](https://github.com/hebasto) | **[Maintenance & Tech Debt]** *(Activity: 2 review events)*
> This PR cleans up include-what-you-use (IWYU) warnings in the policy fees module and enforces them as build errors. This improves source code cleanliness and prevents header bloat.

**Technical Details:** The PR updates headers in `src/policy/fees` to explicitly include only the definitions they directly use, removing transitive dependencies. It also updates the build system or linter configuration to treat IWYU warnings in this specific module as hard errors. This ensures that future modifications to the policy fees code maintain strict include hygiene and do not reintroduce header pollution.

#### [#37228: test: Bump UV_HTTP_RETRIES 3 -> 5](https://github.com/bitcoin/bitcoin/pull/37228)
**Author:** [@maflcko](https://github.com/maflcko) | **[Maintenance & Tech Debt]** *(Activity: 2 review events)*
> This PR increases the HTTP retry limit for the UV library in the test environment from 3 to 5. It reduces flaky test failures caused by transient network glitches.

**Technical Details:** The test framework configuration controlling libuv HTTP request retries (`UV_HTTP_RETRIES`) is bumped from 3 to 5 attempts. This directly mitigates intermittent test failures in environments where external resources or internal mock servers experience brief network timeouts or connection resets. It is a pure testing resilience improvement with no production impact.

## 🔍 Under Review (Hot PRs)
The most actively discussed and reviewed open pull requests right now.

#### [#37246: script: cut worst-case Tapscript signature verifications by 80x](https://github.com/bitcoin/bitcoin/pull/37246)
**Author:** [@darosior](https://github.com/darosior) | **[Security & Consensus]** *(Activity: 17 review events this week)*
> Optimizes Tapscript signature verification routines to drastically reduce worst-case execution times by up to 80x. This protects Bitcoin Core nodes from CPU-exhaustion Denial of Service attacks.

#### [#37237: init: error if no file descriptors are left for peers](https://github.com/bitcoin/bitcoin/pull/37237)
**Author:** [@enochaz](https://github.com/enochaz) | **[Security & Consensus]** *(Activity: 9 review events this week)*
> Improves node initialization safety by checking available file descriptors against peer limits. It halts startup if system resources are insufficient to handle peer connections.

#### [#37256: build: Drop LSArchitecturePriority from Apple plist](https://github.com/bitcoin/bitcoin/pull/37256)
**Author:** [@maflcko](https://github.com/maflcko) | **[Maintenance & Tech Debt]** *(Activity: 8 review events this week)*
> Removes the deprecated `LSArchitecturePriority` key from the Apple property list (plist) bundle. This aligns the macOS build process with modern Apple platform requirements.

#### [#36318: validation: Ensure Invalid ValidationState has result](https://github.com/bitcoin/bitcoin/pull/36318)
**Author:** [@optout21](https://github.com/optout21) | **[Maintenance & Tech Debt]** *(Activity: 7 review events this week)*
> This PR ensures that any `ValidationState` marked as invalid always contains a specific error result. This improves the robustness and clarity of error reporting within the validation subsystem.

#### [#37206: test: cover peer punishments for headers of invalidated blocks](https://github.com/bitcoin/bitcoin/pull/37206)
**Author:** [@danielabrozzoni](https://github.com/danielabrozzoni) | **[Maintenance & Tech Debt]** *(Activity: 7 review events this week)*
> This test PR adds coverage for peer punishments when invalid block headers are received. It ensures nodes correctly penalize misbehaving peers.

## 🗓️ Dev Meeting
Summary of the core dev IRC meeting on 2026-12-17 with 25 participants.

- Fuzzing WG Update: eugenesiegel reported reviewing and running the IPC fuzzing PR and handling bedrock PRs from LN developers.
- Erlay WG Update: sr_gi announced an upcoming updated rework pushed to GitHub, providing a simpler version without extensions.
- Addr-Relay WG Update: b10c identified a root cause for waves of unreachable address gossiping occurring when blocks take longer than 30 minutes to find due to outbound connection self-announcements.
- Formal Methods / AI Review: sedited presented experiments running automated PR reviews using throw-away patches and models via RalphBot, with l0rinc querying false-positive rates and token costs.

**Action Items:**
- sr_gi to push updated Erlay rework to GitHub and break down the large PR in the working group.
- b10c to document the addr-relay self-announcement investigation on bnoc.xyz.

## 🗣️ Research & Governance
Top active threads across mailing lists and research forums.

### [Why Bitcoin needs to move off secp256k1 quickly](https://delvingbitcoin.org/t/why-bitcoin-needs-to-move-off-secp256k1-quickly/3588/45)
**Source:** Delving | **Started By:** {'username': 'Tim Ruffing', 'uuid': 'can_tim_ruffing'} | **Messages:** 7
> Bitcoin developers are discussing how to better protect the network against theoretical mathematical attacks on its underlying cryptography. The goal is to proactively strengthen digital signatures to keep user funds secure long into the future.

**Technical Details:** The thread evaluates the urgency and architectural implications of adopting post-quantum or alternative elliptic curve signature schemes for Bitcoin hardening. Contributors debate the asymmetry of institutional upgrade timelines and the historical precedent of cryptographic agility. A central theme is evaluating defense-in-depth principles, specifically contrasting hashed public key designs like P2PKH against newer Taproot structures. The community is weighing whether immediate protocol changes are necessary or if current risk models allow for a more measured transition schedule.

### [[bitcoindev] Idea vetting: MSE-1, a migration-safety envelope for
 post-quantum Bitcoin migration](https://gnusha.org/pi/bitcoindev/CAHC0vspTpKyzdFNH9k6ZSnO2RdfbP=Arx=FrUm53RaJ3AZxjRQ@mail.gmail.com)
**Source:** Mailing List | **Started By:** {'username': 'EslaM “Mr_X” HeshAM', 'uuid': 'auto_eslam_mr_x_hesham'} | **Messages:** 3
> Developers are exploring strategies to secure existing Bitcoin holdings against future quantum computing threats. This research ensures Bitcoin can safely transition user funds to quantum-resistant cryptography without disrupting the network.

**Technical Details:** The discussion evaluates 'Q-Migrate,' an independent research proposal tackling the complex operational migration of existing UTXOs to post-quantum signatures. Recent replies analyze how existing standards like PSBT (BIP 174 and BIP 370) handle the necessary transaction workflows and display requirements. Participants are vetting the feasibility of these transition paths, focusing on how PSBT extensions and legacy sunset mechanisms integrate into the migration architecture. Next steps involve rigorous feedback on edge cases regarding key management and wallet interaction during the migration process.

### [[bitcoindev] Calendar-slotted stateful signing and role-encoded seed
 phrases for SHRINCS](https://gnusha.org/pi/bitcoindev/CAMFE_MqQz2A0Y8WXmPqoP17s_pt-nH8rygz13uRggsjc=niFvA@mail.gmail.com)
**Source:** Mailing List | **Started By:** {'username': 'Brian Goss', 'uuid': 'auto_brian_goss'} | **Messages:** 3
> Developers are exploring how Bitcoin can serve as a reliable time clock to improve data recovery and security. This helps ensure that restored wallets and systems stay accurate without relying on traditional clocks.

**Technical Details:** The discussion focuses on managing SHRINCS signatures and state cutoffs by leveraging Bitcoin block height as a decentralized clock. Connor Avila notes similarities with P2QOP recovery methods, utilizing block height validated against user-perceived dates. Other contributors raise critical questions regarding edge cases, specifically how to handle partial records and maintain strict state cutoffs. The next steps involve refining these cutoff assumptions to ensure robust synchronization during post-restore keying.

### [P2QOP: a gated Schnorr leaf and a hash-based one-time key in one output](https://delvingbitcoin.org/t/p2qop-a-gated-schnorr-leaf-and-a-hash-based-one-time-key-in-one-output/3650/1)
**Source:** Delving | **Started By:** {'username': 'Connor Avila', 'uuid': 'auto_connor_avila'} | **Messages:** 3
> Bitcoin developers are discussing how to design new address types using advanced cryptographic keys that automatically retire after a single use, enhancing long-term security. This improvement aims to make future Bitcoin transactions safer and more efficient without requiring disruptive network upgrades later.

**Technical Details:** The architectural debate centers on whether a secp256k1 leaf script can be embedded in a new output type without creating legacy maintenance debt or necessitating a future soft fork to disable it. Connor Avila's latest proposal introduces a default address structure holding four W keys in a compact tree arrangement, consisting of three standard keys and one certificate key. Each spend operation consumes the next available unused position sequentially, ensuring that the signing key never signs a second time. Developers must evaluate how this stateful consumption model interacts with existing script evaluation limits, mempool policies, and compact block propagation. Resolving this requires formalizing the key-rotation state machine within the proposed output descriptor framework.

### [Subject: Question About the Technical Direction of Bitcoin’s Post-Quantum Upgrade](https://delvingbitcoin.org/t/subject-question-about-the-technical-direction-of-bitcoin-s-post-quantum-upgrade/3654/1)
**Source:** Delving | **Started By:** {'username': 'Mrkkk1999', 'uuid': 'auto_mrkkk1999'} | **Messages:** 3
> Bitcoin developers are discussing how to protect the network from future quantum computers. The goal is to ensure your funds remain safe for decades to come.

**Technical Details:** The discussion centers on preparing Bitcoin for post-quantum cryptography by shifting away from a mindset of finding a single permanent algorithm. Instead, developers argue for a flexible architectural framework that can adapt to evolving cryptographic standards. This requires designing future upgrade paths that can transition smoothly between different quantum-resistant schemes without causing catastrophic network splits. The community is evaluating how to balance long-term security guarantees with the practical challenges of implementing cryptographic agility within Bitcoin's rigid consensus rules.

## 🏆 Contributor Shoutouts
### ✍️ Top Authors
The most active PR authors this week: [@fanquake](https://github.com/fanquake), [@maflcko](https://github.com/maflcko), [@hebasto](https://github.com/hebasto), [@l0rinc](https://github.com/l0rinc), [@achow101](https://github.com/achow101)

### 🕵️ Top Reviewers
Providing critical review and testing: [@maflcko](https://github.com/maflcko), [@fanquake](https://github.com/fanquake), [@hebasto](https://github.com/hebasto), [@hitechhayekian](https://github.com/hitechhayekian), [@l0rinc](https://github.com/l0rinc)
