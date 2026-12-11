# Ferreal project guidance

- Follow the [Azazel Labs principles](https://github.com/Azazel-Labs/.github/blob/main/PRINCIPLES.md).
- Work on `main` in small commits with subjects describing the change for a user. Do not create PRs unless
  explicitly requested. Never add AI attribution or agent authorship.
- Keep Rust/C++ ABI changes consistent across `ferreal-model`, the macros and `ferreal-build`. Cover new ABI
  types in the compiled mock-engine round trip, including values that catch narrowing or signedness errors.
- Run `cargo xtask test` and `cargo xtask lint`. The former includes the .NET exporter and generated native
  integration. A mock-engine pass is not proof of a real Unreal build; verify affected engine integrations too.
- Version changes go through `cargo xtask bump`; see [RELEASING.md](RELEASING.md). Release only after green CI.
- Do not overlap Cargo commands or Unreal builds that invoke Cargo.
