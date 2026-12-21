# galivelop-model-creator

**English** · [Español](README.es.md)

A workbench to build AI models of any kind for any Galivelop repo, and to learn how they work along the way. Its
first case is a family of development models, one per role of the Galivelop local coding agent, that make the most of
a Steam Deck. The first stable release (`1.0.0`) is the workbench proven end to end: a role model that beats its
baseline on the Deck, plus a second model of a different kind. The repo holds how models are made, never the models:
weights and datasets stay on the machine that builds them.

## Status

Beta: the workbench is being built, version by version. Every `0.x` release is a beta. The design is in the
[DDD](docs/ddd.md) and the delivery order, by version, in the [roadmap](docs/roadmap.md); both are in Spanish.

## How it is developed

With [Galivelop-workflow](https://github.com/Zeldris/Galivelop-workflow). Branches: work branch → pull request →
`version/X.Y.Z` → pull request → `main`. The rules for agents are in [`AGENTS.md`](AGENTS.md).

## License

- Code: [MIT](LICENSE).
- Content (documents, data, texts): [CC BY-NC-SA 4.0](LICENSE-content.md).
- Third-party material, under its own license: [THIRD-PARTY.md](THIRD-PARTY.md).
