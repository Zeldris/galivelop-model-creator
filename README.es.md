# galivelop-model-creator

[English](README.md) · **Español**

Una mesa para crear modelos de IA de cualquier tipo para cualquier repo Galivelop, y para aprender cómo funcionan
mientras se construyen. Su primer caso es una familia de modelos de desarrollo, uno por rol del agente de programación
local de Galivelop, que exprimen la Steam Deck. La primera versión estable (`1.0.0`) es la mesa probada de punta a
punta: un modelo de rol que gana a su línea base en la Deck y un segundo modelo de otro tipo. El repo contiene la forma
de generar los modelos, nunca los modelos: pesos y datos se quedan en la máquina que los genera.

## Estado

Beta, fase de diseño (`0.0.0`): todavía no hay código. Todas las versiones `0.x` son beta. El diseño está en el
[DDD](docs/ddd.md) y el orden de entrega, por versiones, en el [roadmap](docs/roadmap.md).

## Cómo se desarrolla

Con [Galivelop-workflow](https://github.com/Zeldris/Galivelop-workflow). Ramas: rama de trabajo → pull request →
`version/X.Y.Z` → pull request → `main`. Las reglas para agentes están en [`AGENTS.md`](AGENTS.md).

## Licencia

- Código: [MIT](LICENSE).
- Contenido (documentos, datos, textos): [CC BY-NC-SA 4.0](LICENSE-content.md).
- Material de terceros, con su propia licencia: [THIRD-PARTY.md](THIRD-PARTY.md).
