# Changelog

## [0.10.1](https://github.com/miggo-io/miggo-mcp/compare/v0.10.0...v0.10.1) (2026-12-21)


### Bug Fixes

* MIG-14097 expose inventory single routes in MCP ([#46](https://github.com/miggo-io/miggo-mcp/issues/46)) ([3638d4f](https://github.com/miggo-io/miggo-mcp/commit/3638d4f8c4c501ddfaa418f319ce84b00b90cd39))
* MIG-14606 expose read-only WAF rules in MCP ([#48](https://github.com/miggo-io/miggo-mcp/issues/48)) ([4fa3fae](https://github.com/miggo-io/miggo-mcp/commit/4fa3faeae05fe549e1a5a40b9da5c2e6797654eb))

## [0.10.0](https://github.com/miggo-io/miggo-mcp/compare/v0.9.0...v0.10.0) (2026-10-15)


### Features

* DAQ-185 MCP wrappers for the new Public API endpoints ([#43](https://github.com/miggo-io/miggo-mcp/issues/43)) ([ba7c118](https://github.com/miggo-io/miggo-mcp/commit/ba7c11857f96060e23c233e7dd405ca338dcba13))


### Bug Fixes

* MIG-14046 support sorting vulnerabilities by riskScore ([#45](https://github.com/miggo-io/miggo-mcp/issues/45)) ([778fcd6](https://github.com/miggo-io/miggo-mcp/commit/778fcd6230d31777a047b9533c8a7df2f7d8539c))

## [0.9.0](https://github.com/miggo-io/miggo-mcp/compare/v0.8.2...v0.9.0) (2026-09-17)


### Features

* PIP-1506 add is_ai_related filter to services, endpoints and third parties ([#41](https://github.com/miggo-io/miggo-mcp/issues/41)) ([b7f4eeb](https://github.com/miggo-io/miggo-mcp/commit/b7f4eebfbcf080fd7cc7c0474954d4b8b95ada7a))

## [0.8.2](https://github.com/miggo-io/miggo-mcp/compare/v0.8.1...v0.8.2) (2026-08-05)


### Bug Fixes

* cap mcp SDK below 2.0 to unbreak fresh installs ([#39](https://github.com/miggo-io/miggo-mcp/issues/39)) ([bf8d090](https://github.com/miggo-io/miggo-mcp/commit/bf8d090d329d0c9226363eec470c76968cff13ce))

## [0.8.1](https://github.com/miggo-io/miggo-mcp/compare/v0.8.0...v0.8.1) (2026-08-05)


### Bug Fixes

* COP-498 add domains and cloud resources tools ([#37](https://github.com/miggo-io/miggo-mcp/issues/37)) ([e14dd30](https://github.com/miggo-io/miggo-mcp/commit/e14dd30dfe31af2ea871b33c95fe3e1259f0dc49))

## [0.8.0](https://github.com/miggo-io/miggo-mcp/compare/v0.7.0...v0.8.0) (2026-07-28)


### Features

* COP-500 expose finding/vulnerability evidence, COP-499 add data source tools ([#35](https://github.com/miggo-io/miggo-mcp/issues/35)) ([c497124](https://github.com/miggo-io/miggo-mcp/commit/c497124689e2f99fb9148a3b5ee48f3c6faf5160))

## [0.7.0](https://github.com/miggo-io/miggo-mcp/compare/v0.6.0...v0.7.0) (2026-06-25)


### Features

* COP-737 add service downstream tools ([#33](https://github.com/miggo-io/miggo-mcp/issues/33)) ([fc90161](https://github.com/miggo-io/miggo-mcp/commit/fc90161ad5041cea89e230bcf5cd386fa51fa2cc))

## [0.6.0](https://github.com/miggo-io/miggo-mcp/compare/v0.5.4...v0.6.0) (2026-06-09)


### Features

* identify outbound requests to Miggo API via User-Agent (COP-754) ([#31](https://github.com/miggo-io/miggo-mcp/issues/31)) ([39798a4](https://github.com/miggo-io/miggo-mcp/commit/39798a401bf72eab255b0b63b8550a6f98a76273))

## [0.5.4](https://github.com/miggo-io/miggo-mcp/compare/v0.5.3...v0.5.4) (2026-04-28)


### Bug Fixes

* migrate to MCPB type=uv runtime ([#28](https://github.com/miggo-io/miggo-mcp/issues/28)) ([f1cf508](https://github.com/miggo-io/miggo-mcp/commit/f1cf508b09f07e79932fa1a8460f701384fb5842))

## [0.5.3](https://github.com/miggo-io/miggo-mcp/compare/v0.5.2...v0.5.3) (2026-04-21)


### Bug Fixes

* eliminate MCP stdio parse errors on first install ([#26](https://github.com/miggo-io/miggo-mcp/issues/26)) ([0ee2db4](https://github.com/miggo-io/miggo-mcp/commit/0ee2db44ad08553636f2f3053f186e0b55438272))

## [0.5.2](https://github.com/miggo-io/miggo-mcp/compare/v0.5.1...v0.5.2) (2026-04-14)


### Bug Fixes

* update display name to Miggo ([#24](https://github.com/miggo-io/miggo-mcp/issues/24)) ([4d8cd37](https://github.com/miggo-io/miggo-mcp/commit/4d8cd3756a5875034a9d867eae849edac99d40da))

## [0.5.1](https://github.com/miggo-io/miggo-mcp/compare/v0.5.0...v0.5.1) (2026-03-24)


### Documentation

* rewrite README for public launch, add CONTRIBUTING.md ([#20](https://github.com/miggo-io/miggo-mcp/issues/20)) ([a56aac0](https://github.com/miggo-io/miggo-mcp/commit/a56aac023f188b44b5cd792bb8b68c52af603f2e))

## [0.5.0](https://github.com/miggo-io/miggo-public-mcp/compare/v0.4.1...v0.5.0) (2026-03-15)


### Features

* add tool annotations and clean up binary packaging ([#15](https://github.com/miggo-io/miggo-public-mcp/issues/15)) ([8f3fc46](https://github.com/miggo-io/miggo-public-mcp/commit/8f3fc4626620eae134fa40d5424f8caf13520739))


### Bug Fixes

* add Windows platform_overrides to mcp_config ([#17](https://github.com/miggo-io/miggo-public-mcp/issues/17)) ([254eaa6](https://github.com/miggo-io/miggo-public-mcp/commit/254eaa6bc5a3117a808258cb029e08515583fbec))
* **config:** use correct JSONPath for uv.lock version bumping ([#18](https://github.com/miggo-io/miggo-public-mcp/issues/18)) ([d7632a1](https://github.com/miggo-io/miggo-public-mcp/commit/d7632a18a4944c255a4b0740d2c5fa21eff94408))

## [0.4.1](https://github.com/miggo-io/miggo-public-mcp/compare/v0.4.0...v0.4.1) (2026-02-22)


### Bug Fixes

* include icon.png in MCPB staging bundle ([6d6ad3f](https://github.com/miggo-io/miggo-public-mcp/commit/6d6ad3fd9c855d982da8c931d0f32f8fd73a657f))

## [0.4.0](https://github.com/miggo-io/miggo-public-mcp/compare/v0.3.0...v0.4.0) (2026-02-22)


### Features

* prepare MCPB manifest for Claude Desktop Extension submission ([6bfecb1](https://github.com/miggo-io/miggo-public-mcp/commit/6bfecb144aa423550ea894cf44d1563894d7d484))

## [0.3.0](https://github.com/miggo-io/miggo-public-mcp/compare/v0.2.1...v0.3.0) (2025-11-04)


### Features

* add dependencies tools for software dependency management ([#9](https://github.com/miggo-io/miggo-public-mcp/issues/9)) ([1089b06](https://github.com/miggo-io/miggo-public-mcp/commit/1089b06936fad24a719331336d33a5cf716a187a))
* implement client-side pagination for search tools ([#7](https://github.com/miggo-io/miggo-public-mcp/issues/7)) ([30f0d99](https://github.com/miggo-io/miggo-public-mcp/commit/30f0d9998a41e98be9a1a313e361d80a87632da3))


### Documentation

* Simple example prompts ([#10](https://github.com/miggo-io/miggo-public-mcp/issues/10)) ([fd57986](https://github.com/miggo-io/miggo-public-mcp/commit/fd5798648f0af5d3df0c0c0416aa0604958d375b))

## [0.2.1](https://github.com/miggo-io/miggo-public-mcp/compare/v0.2.0...v0.2.1) (2025-10-29)


### Bug Fixes

* Tighten tool specs ([#3](https://github.com/miggo-io/miggo-public-mcp/issues/3)) ([796483c](https://github.com/miggo-io/miggo-public-mcp/commit/796483ce327a9459b1f01d3c0919891f9c8ce83b))

## [0.2.0](https://github.com/miggo-io/miggo-public-mcp/compare/v0.1.0...v0.2.0) (2025-10-26)


### Features

* add Miggo public API client layer ([16efc26](https://github.com/miggo-io/miggo-public-mcp/commit/16efc26ed9350b8f11666e2842ee3022b1192bda))
* add services tools for Miggo API ([aa88b1c](https://github.com/miggo-io/miggo-public-mcp/commit/aa88b1ca24dd205877e4b6677422f30fe2b5ba55))
* add uv bootstrap runner ([6667008](https://github.com/miggo-io/miggo-public-mcp/commit/66670083d8dc613a1e4f65b62e2f5a8560bcb3c6))
* **build:** add support for standalone executable and MCPB bundle ([a8eb769](https://github.com/miggo-io/miggo-public-mcp/commit/a8eb769d70acf4713f4a8f55cc056712b21ec6ea))
* expand Miggo public API tooling ([01736ca](https://github.com/miggo-io/miggo-public-mcp/commit/01736ca966652702b30e9df1362e52d590fe482a))
* scaffold Miggo public server package ([8db42e5](https://github.com/miggo-io/miggo-public-mcp/commit/8db42e57d6b5bb3d023c6b0d4b49dd7fc9857441))
* wire configuration into public server bootstrap ([e382e84](https://github.com/miggo-io/miggo-public-mcp/commit/e382e8455bfc81d5212138ab557a89162e798135))


### Bug Fixes

* address ruff lint warnings ([2c2bb95](https://github.com/miggo-io/miggo-public-mcp/commit/2c2bb95bfe6eb7bb8116d9fb4954e451f895f590))
* async client lifetime ([41d1d76](https://github.com/miggo-io/miggo-public-mcp/commit/41d1d76830c13b1adc924e42604473355d182d48))
* **auth:** add session jwt logging instrumentation ([b89a742](https://github.com/miggo-io/miggo-public-mcp/commit/b89a74252420d5226d6850fa7e9b9be576a12262))
* **config:** remove field aliases to enable proper env var loading ([b1157cd](https://github.com/miggo-io/miggo-public-mcp/commit/b1157cdcd762633b1ef573ecc967c9d38aaab360))
* **tools:** handle numeric parameters from MCP protocol ([9f592a5](https://github.com/miggo-io/miggo-public-mcp/commit/9f592a534080d7e251338d89d5ca091b920fe66a))


### Documentation

* document Miggo public server usage ([65c440d](https://github.com/miggo-io/miggo-public-mcp/commit/65c440d19dcee850c6bcc6104e588daa6a1c73ab))
* move planning docs into specs ([cef7411](https://github.com/miggo-io/miggo-public-mcp/commit/cef74114dab11c4987556fea7ec80dbdee909427))
