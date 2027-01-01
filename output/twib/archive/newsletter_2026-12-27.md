# 📰 This Week in Bitcoin (2026-12-21 to 2026-12-27)

## 📌 The TL;DR
- Refining the deterministic build system and test suite robustness through dependency cleanup, removal of unnecessary PATH lookups, and improved mocktime utilization.
- Advanced protocol-level discussions focusing on major long-term cryptography upgrade proposals (such as Waystone and Hashstone) alongside strategies for handling unmigrated coins and public-key confidentiality.

## 🚢 Core Code (Merged This Week)
The most critical pull requests merged into Bitcoin Core, ordered by community review activity.

#### [#37303: guix: drop vendored realpath.bash](https://github.com/bitcoin/bitcoin/pull/37303)
**Author:** [@fanquake](https://github.com/fanquake) | **[Maintenance & Tech Debt]** *(Activity: 6 review events)*
> This Guix build system change drops the vendored realpath.bash script. It cleans up the repository by leveraging host or toolchain-provided utilities.

**Technical Details:** The PR removes the vendored realpath.bash utility from the Guix build scripts, relying instead on standardized tools present in the modern build environment. This reduces code bloat and maintenance overhead associated with carrying duplicated shell helper scripts. The Guix determinism pipeline is verified to ensure cross-platform compilation remains unaffected.

#### [#37286: iwyu: Do not expose private Boost headers](https://github.com/bitcoin/bitcoin/pull/37286)
**Author:** [@hebasto](https://github.com/hebasto) | **[Maintenance & Tech Debt]** *(Activity: 6 review events)*
> This Include What You Use (IWYU) fix prevents the accidental exposure of private Boost headers. It cleans up header inclusion dependencies across the codebase.

**Technical Details:** The PR restricts header inclusion visibility by cleaning up transitive dependencies involving private Boost components, aligning with IWYU guidelines. By preventing external source files from implicitly relying on unexposed Boost internals, the codebase reduces compilation coupling. This guards against future build breakage when updating external dependencies.

#### [#37332: test: avoid PATH lookup in rpc_signer.py](https://github.com/bitcoin/bitcoin/pull/37332)
**Author:** [@C-Elias](https://github.com/C-Elias) | **[Maintenance & Tech Debt]** *(Activity: 5 review events)*
> This change updates rpc_signer.py to avoid relying on the system PATH lookup for external signers. It hardens the test environment by referencing specific binaries safely.

**Technical Details:** The functional test rpc_signer.py is refactored to explicitly bypass system PATH evaluations when locating signer binaries or mocking tools. By avoiding implicit PATH lookups, the test prevents accidental execution of unintended host binaries and ensures hermetic test execution. This is a targeted improvement to test isolation and environment security.

#### [#2020: tools: fix check-abi.sh with a single argument](https://github.com/bitcoin-core/secp256k1/pull/2020)
**Author:** [@xanimo](https://github.com/xanimo) | **[Maintenance & Tech Debt]** *(Activity: 4 review events)*
> Fixes an argument handling bug in the check-abi.sh verification tool within the secp256k1 library. This ensures continuous integration and ABI compliance checks run reliably.

**Technical Details:** The shell script check-abi.sh previously failed when invoked with a single argument due to improper parameter expansion or bounds checking. This patch adjusts the script's argument parsing logic to gracefully handle single-input scenarios. It ensures robust automated testing pipelines for library symbol exports without changing underlying cryptographic logic.

#### [#2026: examples: erase the keypair in silentpayments](https://github.com/bitcoin-core/secp256k1/pull/2026)
**Author:** [@xanimo](https://github.com/xanimo) | **[Security & Consensus]** *(Activity: 3 review events)*
> Updates the silentpayments usage example to securely erase sensitive keypair material from memory. This prevents residual cryptographic keys from lingering in RAM.

**Technical Details:** The PR modifies the silentpayments example code to explicitly overwrite the keypair structure using secure memory wiping functions before it goes out of scope or is deallocated. By preventing sensitive scalar and point data from persisting in unmanaged memory pages, it aligns the example with best practices for cryptographic hygiene. This avoids potential side-channel vulnerabilities in downstream applications referencing the example.

#### [#37350: test: catch rejected transactions in feature_fee_estimation](https://github.com/bitcoin/bitcoin/pull/37350)
**Author:** [@l0rinc](https://github.com/l0rinc) | **[Maintenance & Tech Debt]** *(Activity: 3 review events)*
> This PR improves the feature_fee_estimation functional test by catching rejected transactions properly. It ensures that intermittent test failures are avoided, increasing test suite reliability.

**Technical Details:** The test framework updates the feature_fee_estimation script to explicitly intercept transaction rejections rather than letting them cause unhandled test exceptions. By gracefully handling unexpected mempool rejections, the test state remains synchronized and robust against timing variations. This maintenance change directly improves the predictability of Bitcoin Core's continuous integration pipeline.

#### [#36987: test: use mocktime in p2p_tx_privacy.py](https://github.com/bitcoin/bitcoin/pull/36987)
**Author:** [@Waridi318](https://github.com/Waridi318) | **[Maintenance & Tech Debt]** *(Activity: 3 review events)*
> This update introduces mocktime usage to the p2p_tx_privacy.py functional test. It eliminates wall-clock time dependencies to ensure deterministic test execution.

**Technical Details:** The PR modifies p2p_tx_privacy.py to control the node's internal time using mocktime commands instead of relying on real system time progression. This prevents race conditions and flaky test behaviors caused by heavily loaded CI runners or slow execution environments. Consequently, the test suite gains higher determinism for privacy-related P2P timing assertions.

#### [#37236: depends: add _LIBCPP_HARDENING_MODE_DEBUG to darwin DEBUG flags](https://github.com/bitcoin/bitcoin/pull/37236)
**Author:** [@fanquake](https://github.com/fanquake) | **[Maintenance & Tech Debt]** *(Activity: 3 review events)*
> This dependency build fix adds the _LIBCPP_HARDENING_MODE_DEBUG flag to Darwin debug configurations. It enhances runtime error checking on macOS builds.

**Technical Details:** The depends package configuration for macOS is updated to pass _LIBCPP_HARDENING_MODE_DEBUG when building LLVM libc++ in debug mode. This enables additional assertion checks within the standard library implementation during development and debugging sessions. It helps catch memory safety and iterator invalidation bugs early on Darwin platforms.

#### [#37239: [30.x] Finalise v30.6](https://github.com/bitcoin/bitcoin/pull/37239)
**Author:** [@fanquake](https://github.com/fanquake) | **[Maintenance & Tech Debt]** *(Activity: 3 review events)*
> This release engineering commit finalizes version 30.6 for the 30.x branch. It handles administrative tagging and version metadata updates.

**Technical Details:** The commit updates version constants, release metadata, and tracking files to formally close out the 30.6 release cycle on the release branch. It ensures downstream packagers and automated build systems correctly identify the codebase state. No functional consensus or wallet logic is altered.

#### [#37307: test: match the address and amount on the same sendall output](https://github.com/bitcoin/bitcoin/pull/37307)
**Author:** [@l0rinc](https://github.com/l0rinc) | **[Maintenance & Tech Debt]** *(Activity: 2 review events)*
> This PR fixes a functional test assertion to precisely match addresses and amounts on specific sendall transaction outputs. It prevents false test passes and strengthens wallet regression coverage.

**Technical Details:** The test logic for sendall operations is adjusted to evaluate transaction outputs by cross-referencing both destination addresses and exact quantities simultaneously. Previously, loose matching could allow malformed output structures to bypass assertions undetected. This refinement guarantees that the sendall RPC builds precisely expected transaction templates.

#### [#37315: wallet: doc: fix typo on m_min_change_target comment](https://github.com/bitcoin/bitcoin/pull/37315)
**Author:** [@brunoerg](https://github.com/brunoerg) | **[Maintenance & Tech Debt]** *(Activity: 1 review events)*
> This PR corrects a typographical error in a code comment regarding the m_min_change_target variable within the wallet component. It improves code readability and developer onboarding.

**Technical Details:** The documentation update fixes a spelling mistake in the inline code comments for m_min_change_target inside the wallet source files. No functional changes, logic modifications, or execution paths are altered by this commit. It strictly serves to maintain high code documentation standards.

## 🔍 Under Review (Hot PRs)
The most actively discussed and reviewed open pull requests right now.

#### [#36318: validation: Ensure Invalid ValidationState has result](https://github.com/bitcoin/bitcoin/pull/36318)
**Author:** [@optout21](https://github.com/optout21) | **[Maintenance & Tech Debt]** *(Activity: 6 review events this week)*
> This PR ensures that any `ValidationState` marked as invalid always contains a specific error result. This improves the robustness and clarity of error reporting within the validation subsystem.

#### [#37303: guix: drop vendored realpath.bash](https://github.com/bitcoin/bitcoin/pull/37303)
**Author:** [@fanquake](https://github.com/fanquake) | **[Maintenance & Tech Debt]** *(Activity: 6 review events this week)*
> This Guix build system change drops the vendored realpath.bash script. It cleans up the repository by leveraging host or toolchain-provided utilities.

#### [#37332: test: avoid PATH lookup in rpc_signer.py](https://github.com/bitcoin/bitcoin/pull/37332)
**Author:** [@C-Elias](https://github.com/C-Elias) | **[Maintenance & Tech Debt]** *(Activity: 5 review events this week)*
> This change updates rpc_signer.py to avoid relying on the system PATH lookup for external signers. It hardens the test environment by referencing specific binaries safely.

#### [#35224: wallet: importdescriptors should output the request on error](https://github.com/bitcoin/bitcoin/pull/35224)
**Author:** [@kevkevinpal](https://github.com/kevkevinpal) | **[Wallet & User Tools]** *(Activity: 4 review events this week)*
> The `importdescriptors` RPC command now includes the original request data in its error messages. This greatly simplifies debugging for users by providing immediate context on what input caused an import failure.

#### [#37286: iwyu: Do not expose private Boost headers](https://github.com/bitcoin/bitcoin/pull/37286)
**Author:** [@hebasto](https://github.com/hebasto) | **[Maintenance & Tech Debt]** *(Activity: 4 review events this week)*
> This Include What You Use (IWYU) fix prevents the accidental exposure of private Boost headers. It cleans up header inclusion dependencies across the codebase.

## 🗓️ Dev Meeting
Summary of the core dev IRC meeting on 2026-12-24 with 2 participants.

- [General Sync]: Weekly developer sync cancelled due to Christmas holiday absence, with zero proposed technical topics or PR discussions submitted on IRC.

## 🗣️ Research & Governance
Top active threads across mailing lists and research forums.

### [Hashstone: Hashcover + P-521](https://delvingbitcoin.org/t/hashstone-hashcover-p-521/3835/35)
**Source:** Delving | **Started By:** {'username': "James O'Beirne", 'uuid': 'can_james_o_beirne'} | **Messages:** 219
> Developers are debating whether to add the P-521 elliptic curve standard to Bitcoin via 'Hashstone' to meet diverse security demands. The discussion centers on balancing rapid feature requests with Bitcoin's core need for long-term stability and cautious upgrade cycles.

**Technical Details:** The thread explores the 'Hashstone' proposal—Hashcover extended with P-521 ECC support—prompting a debate over upgrade frequency and cryptographic agility. Critics argue against frequent soft forks due to trust accumulation risks, while supporters demand clear, objective criteria for future feature additions rather than vague delays. Proposals like a tripwire to potentially disable the secp256k1 spending path are being floated to mitigate risk. Ultimately, developers must decide the precise criteria and governance framework for introducing alternative curves and leaf types without destabilizing the protocol.

### [Waystone: Bitcoin cryptography upgrade proposal](https://delvingbitcoin.org/t/waystone-bitcoin-cryptography-upgrade-proposal/3789/131)
**Source:** Delving | **Started By:** {'username': 'Pieter Wuille', 'uuid': 'can_pieter_wuille'} | **Messages:** 150
> Bitcoin developers are discussing proposals like Waystone to secure the network's long-term monetary foundation and prevent subtle technical tampering. These updates help protect the currency's integrity and ensure users retain full confidence in hard money.

**Technical Details:** The discussion revolves around the Waystone proposal, addressing consensus malleability and the implementation of specific tripwires for curve types like K1 and R1. Contributors are weighing the practical risks of protocol-level malleability against the philosophical resilience of monetary confidence. The architectural debate centers on how to safely upgrade leaf types and enforce expected deprecations without disrupting the network. Next steps involve refining these tripwire mechanisms based on community feedback to ensure robust consensus rules.

### [Waystone in the Fog of War](https://delvingbitcoin.org/t/waystone-in-the-fog-of-war/3980/1)
**Source:** Delving | **Started By:** {'username': '7d5x9', 'uuid': 'auto_7d5x9'} | **Messages:** 64
> Developers are fiercely debating the security assumptions behind Waystone and how public keys are handled. The goal is to ensure long-term network safety without overcomplicating protocol rules.

**Technical Details:** The debate centers on whether treating public keys as cryptographic secrets is a viable baseline assumption for emergency scenarios or if it introduces critical fragility. Critics argue that real-world deployment realities conflict with theoretical threat models, leading to debates over false dichotomies and strawman interpretations. Meanwhile, participants are scrutinizing whether any demonstrated weakening of current primitives exists to justify the proposed architectural shifts. Moving forward, the community must rigorously test these cryptographic boundary conditions and reach consensus on practical key-management trade-offs.

### [Unmigrated coins: getting the data on the table](https://delvingbitcoin.org/t/unmigrated-coins-getting-the-data-on-the-table/3834/7)
**Source:** Delving | **Started By:** {'username': 'Jonathan Bulkeley', 'uuid': 'auto_jonathan_bulkeley'} | **Messages:** 31
> Developers are discussing how to handle old, inactive Bitcoin coins to ensure the network stays secure against future cryptographic risks. This proactive planning helps protect user funds and maintain long-term network stability.

**Technical Details:** The discussion focuses on analyzing coin-age distribution data from recent blockchain snapshots, specifically examining older UTXOs across various script types like P2SH. Contributors are cross-validating pipeline scripts to ensure accurate metrics on dormant capital. These findings feed directly into the architectural debate regarding whether a protocol-level freeze or forced migration path is necessary for unmigrated coins before cryptographic breaks occur. Developers must establish reliable age-band classifications to model the economic and consensus impact of freezing stale outputs.

### [Is public-key confidentiality desirable, important, or even possible?](https://delvingbitcoin.org/t/is-public-key-confidentiality-desirable-important-or-even-possible/3802/18)
**Source:** Delving | **Started By:** {'username': 'Jordi', 'uuid': 'auto_jordi'} | **Messages:** 15
> Developers are discussing how to improve wallet privacy and communication protocols. The goal is to make managing Bitcoin safer and more efficient for everyday users.

**Technical Details:** The debate centers on whether wallet software should adopt or adapt the Electrum protocol for improved communication and data handling. Participants are evaluating how address fingerprints and keys are stored, contrasting on-chain transparency with potential off-chain public key exposure extensions. Shridlock clarified that current implementations store address fingerprints since users interact with addresses rather than raw keys, acknowledging that off-chain exposure requires distinct handling. Next steps involve refining data storage mechanisms for both on-chain visibility and off-chain privacy without breaking existing wallet integrations.

## 🏆 Contributor Shoutouts
### 🎉 First-Time Merges
Welcome to the codebase: [@C-Elias](https://github.com/C-Elias)

### ✍️ Top Authors
The most active PR authors this week: [@fanquake](https://github.com/fanquake), [@l0rinc](https://github.com/l0rinc), [@Waridi318](https://github.com/Waridi318), [@C-Elias](https://github.com/C-Elias), [@brunoerg](https://github.com/brunoerg)

### 🕵️ Top Reviewers
Providing critical review and testing: [@maflcko](https://github.com/maflcko), [@rkrux](https://github.com/rkrux), [@hebasto](https://github.com/hebasto), [@l0rinc](https://github.com/l0rinc), [@fanquake](https://github.com/fanquake)
