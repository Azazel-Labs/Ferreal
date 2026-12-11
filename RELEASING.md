# Releases

Work lands on `main` in small commits. Ferreal follows the
[Azazel Labs repository conventions](https://github.com/Azazel-Labs/.github/blob/main/PRINCIPLES.md).

`Cargo.toml`'s `[workspace.package]` version is authoritative. Raise it with
`cargo xtask bump patch|minor|major|X.Y.Z` (Python 3.11+). The command updates the derived internal dependency
requirements and `Cargo.lock` without updating external dependencies. Member packages inherit the version.
CI checks those copies agree. Stable `X.Y.Z` versions are supported; existing versions cannot be reused.

Run `cargo xtask test` and `cargo xtask lint`, then commit the bump as
`Release X.Y.Z: <what changed>` and push `main`. CI checks formatting, warnings as errors, Rust tests, the
exporter, generated C++/Rust integration on Windows and Linux, and the declared minimum Rust version.
Real Unreal builds remain a local check (`cargo xtask ue --test`); hosted runners do not have the licensed engine.

After all CI jobs pass, `auto-release` tags the tested commit if it is still the tip of `main`, then creates a
GitHub release. Notes come from commit subjects since the previous version tag. Red CI does not release;
fix it and the next green push completes the release. Tags are never moved, and CI never commits to `main`.

Ferreal currently ships source through GitHub releases and Git checkouts. It does not publish crates,
prebuilt Unreal binaries or container images; between releases, use a pinned `main` commit. Engine glue and
Rust static libraries are built for the consuming project's engine and target. Crates.io publishing or rolling
binary artifacts would need their own packaging and validation before being added to this flow.
