# Code Nexus: o que cada exercício pede, os conceitos e as respostas às perguntas

O módulo tem duas partes. Os exercícios 0 a 2 constroem a base (classe abstrata, polimorfismo, duck typing). Os exercícios 3 e 4 usam essa base em padrões de projeto (fábrica abstrata, capacidade, estratégia).

---

## Exercício 0 — Data Processor

### O que deve ser feito
- Criar uma classe abstrata `DataProcessor` com dois métodos abstratos, `validate` e `ingest`, e um método concreto, `output`.
- Criar três subclasses (`NumericProcessor`, `TextProcessor`, `LogProcessor`). Cada uma valida e guarda um tipo de dado diferente.
- Cada uma guarda os dados como strings em uma fila. `output` devolve sempre o item mais antigo junto com seu rank e o remove.
- `ingest` com dado inválido precisa lançar exceção.
- No teste, mostrar validações verdadeiras e falsas, uma ingestão inválida capturada e extrações com `output`.

### Conceitos
- **Classe abstrata (`ABC`):** define um contrato que as subclasses precisam cumprir. Ela não pode ser instanciada: `DataProcessor()` dá `TypeError`.
- **`@abstractmethod`:** marca um método que a subclasse é obrigada a implementar. Se esquecer um, a subclasse também não pode ser instanciada. O erro aparece na hora de criar o objeto, não depois.
- **Sobrescrita de método (overriding):** cada subclasse reescreve `validate` e `ingest` com seu próprio comportamento, mantendo o mesmo nome.
- **Método concreto na base:** `output` é escrito uma vez só e herdado pelas três subclasses. Isso é reuso por herança.
- **Assinaturas:** `validate` recebe `Any` em todas as classes, porque não sabe o que vai chegar. Já `ingest` declara o tipo esperado em cada subclasse (`int | float | list[...]`, `str | list[str]` etc.). Isso documenta o contrato e permite ao mypy acusar uma chamada errada. É a origem do aviso proposital em `ingest("foo")`.
- **Exceções como proteção:** mesmo que alguém pule o `validate`, o `ingest` não aceita lixo calado. Isso evita "corromper" o estado interno.

---

## Exercício 1 — Processamento polimórfico de um fluxo de dados

### O que deve ser feito
- Criar a classe `DataStream` com três métodos:
  - `register_processor`: adiciona um processador à lista.
  - `process_stream`: para cada elemento do fluxo, procura o primeiro processador que o valida e envia o elemento para ele. Se nenhum aceitar, imprime um erro.
  - `print_processors_stats`: mostra, para cada processador, o total processado e quanto ainda resta nele.
- No teste: registrar só o numérico, mostrar os erros dos dados recusados, registrar os outros, reenviar o mesmo lote, consumir alguns itens e mostrar as estatísticas atualizadas.

### Conceitos
- **Polimorfismo de subtipo:** `DataStream` guarda uma `list[DataProcessor]`. Ela não sabe nem quer saber se cada item é numérico, texto ou log. Ela chama `validate` e `ingest`, e cada objeto executa a própria versão.
- **Programar para a interface, não para a implementação:** o código de `DataStream` depende só do contrato da classe abstrata.
- **Roteamento por capacidade:** quem decide se um dado é aceito é o próprio processador (`validate`), não o fluxo.

### Pergunta do subject
> *Como o polimorfismo permite ao DataStream lidar com tipos de dados diferentes sem conhecer suas implementações específicas? Quais as vantagens dessa abordagem?*

**Resposta:** `DataStream` só conhece o tipo `DataProcessor` e os métodos garantidos por ele (`validate`, `ingest`, `output`). Quando chama `proc.validate(elemento)`, o Python executa a versão da classe real do objeto. Assim, a decisão "isso é meu?" e "como eu guardo isso?" fica dentro de cada processador, e o fluxo apenas pergunta e encaminha.

Vantagens:
- **Extensível:** para suportar um tipo novo (por exemplo, `ImageProcessor`), basta criar uma subclasse e registrá-la. `DataStream` não muda uma linha (princípio aberto/fechado).
- **Desacoplado:** o fluxo não tem `if isinstance(x, int) ... elif ...`. Cada regra mora na classe responsável por ela.
- **Testável e substituível:** qualquer processador pode ser trocado ou testado isoladamente, desde que cumpra o contrato.
- **Sem duplicação:** o código comum (fila, rank, estatísticas) fica na base.

---

## Exercício 2 — Data Pipeline

### O que deve ser feito
- Criar `ExportPlugin`, herdando de `typing.Protocol`, com o método `process_output(self, data: list[tuple[int, str]]) -> None`.
- Adicionar em `DataStream` o método `output_pipeline(nb, plugin)`, que retira até `nb` itens de cada processador e os entrega ao plugin.
- Criar ao menos dois plugins, CSV e JSON, que montam as strings à mão (sem `import csv`/`json`) e geram saída válida.
- Os plugins **não** herdam de `ExportPlugin`.

### Conceitos
- **Duck typing:** "se anda como pato e grasna como pato, é um pato". Um objeto serve se tiver os métodos certos, independentemente de quem seja sua classe-mãe.
- **`Protocol` (tipagem estrutural):** é a versão verificável do duck typing. O mypy confere se o objeto tem a *estrutura* exigida (um `process_output` com aquela assinatura) e ignora a árvore de herança.
- **Tipagem nominal x estrutural:** com `ABC`, um objeto é compatível porque *declarou* que herda da classe (nominal). Com `Protocol`, é compatível porque *tem a forma certa* (estrutural).
- **Arquitetura de plugins:** o núcleo define um ponto de extensão, e qualquer um pode fornecer uma implementação sem tocar no núcleo.

### Pergunta do subject
> *DataProcessor é uma ABC e ExportPlugin é um Protocol. Os dois restringem o que uma classe deve fornecer. Qual é a diferença real, e por que um sistema de plugins prefere o segundo?*

**Resposta:**

| | `ABC` (`DataProcessor`) | `Protocol` (`ExportPlugin`) |
|---|---|---|
| Como uma classe se torna compatível | Herdando explicitamente da ABC | Apenas tendo os métodos com a assinatura certa |
| Quando é verificado | Em tempo de execução: não instancia se faltar um método abstrato | Em análise estática (mypy); em tempo de execução não há checagem |
| Pode fornecer código pronto | Sim (ex.: `output`, `_store`) | Não é para isso; só descreve a forma |
| Acoplamento | A classe precisa importar e conhecer a base | A classe não precisa saber que o protocolo existe |

O sistema de plugins prefere o `Protocol` porque os plugins costumam ser escritos por terceiros, em outros módulos ou bibliotecas, e às vezes já existem antes do seu sistema. Com `Protocol`:
- o autor do plugin não precisa importar nem herdar nada do seu código, o que reduz a dependência;
- uma classe já existente, que por acaso tem `process_output`, passa a servir sem modificação;
- o núcleo continua tipado: o mypy recusa um plugin que não tenha o método certo.

A `ABC` faz sentido para `DataProcessor` porque ali há uma família real de classes que **compartilham implementação** (fila, rank, `output`) e precisam de garantia em tempo de execução.

---

## Exercício 3 — Fábricas de entidades e capacidades

### O que deve ser feito
- No pacote `ex3/`:
  - `Creature` (ABC): guarda nome e tipo, tem `attack` abstrato e `describe` concreto.
  - `Flameling` e `Pyrodon`: criaturas simples.
  - `TransformCapability` (ABC, **sem** herdar de `Creature`): define `transform` e `revert` abstratos e guarda o estado "transformado", que muda o resultado de `attack`.
  - `Shiftling` e `Morphagon`: herdam de `Creature` **e** de `TransformCapability`.
  - `CreatureFactory` (ABC): define `create_base` e `create_evolved`.
  - `FlameFactory` e `TransformCreatureFactory`: as fábricas concretas.
  - `__init__.py` expõe **apenas as fábricas**.
- `battle.py`: uma função que recebe uma fábrica e testa base e evoluída, e outra que recebe duas fábricas e faz as criaturas base lutarem.
- `capacitor.py`: para a base e a evoluída da fábrica de transformação: descrever, atacar, transformar, atacar de novo, reverter.

### Conceitos
- **Fábrica abstrata (abstract factory):** um objeto cujo trabalho é criar *famílias* de objetos relacionados. O código cliente pede `factory.create_base()` e recebe um `Creature`, sem saber qual classe concreta veio. Trocar a família é trocar a fábrica.
- **Esconder as classes concretas:** o `__init__.py` controla o que o pacote oferece. Se `Flameling` não é exposto, ninguém fora do pacote fica dependente dele, e ele pode ser renomeado ou substituído internamente sem quebrar quem usa.
- **Capacidade (mixin/interface):** uma habilidade modelada como classe abstrata separada, que só os tipos que a têm herdam.
- **Herança múltipla:** `Shiftling(Creature, TransformCapability)` é ao mesmo tempo uma criatura e algo transformável. `isinstance` dá `True` para os dois.
- **Estado que altera comportamento:** o atributo `_transformed` faz o mesmo método `attack` responder de forma diferente.
- **Pacotes:** `__init__.py`, imports relativos (`from .creature import ...`) e `__all__`.

### Pergunta do subject
> *Uma capacidade é uma classe abstrata deliberadamente não-Creature. O que quebraria, ou se tornaria impossível, se você tivesse colocado `transform` e `revert` na classe base Creature?*

**Resposta:**
- **Toda criatura seria obrigada a se transformar.** Se fossem abstratos em `Creature`, `Flameling` e `Pyrodon` teriam que implementá-los, o que é falso no domínio. Restaria escrever métodos vazios ou que lançam `NotImplementedError`. Isso mente sobre o tipo e viola o princípio de substituição de Liskov: quem recebe um `Creature` chamaria `transform()` achando que funciona, e ele não funcionaria.
- **Ficaria impossível distinguir quem tem a habilidade.** Hoje, `isinstance(c, TransformCapability)` responde "essa criatura transforma?". Com tudo na base, todas responderiam sim, e o exercício 4 (estratégia que só aceita quem transforma) não teria como validar.
- **A base incharia a cada capacidade nova.** Voar, nadar, curar... cada habilidade iria para `Creature`, e todas as criaturas precisariam lidar com todas. Com capacidades separadas, cada classe herda só o que de fato sabe fazer (segregação de interfaces).
- **A capacidade não poderia ser reutilizada fora de `Creature`.** Separada, `TransformCapability` poderia ser aplicada a outra hierarquia (um robô, um item) sem que essa hierarquia vire "criatura".

---

## Exercício 4 — Estratégia abstrata

### O que deve ser feito
- No pacote `ex4/`:
  - `BattleStrategy` (ABC) com `is_valid` (a criatura serve para essa estratégia?) e `act` (o que fazer no turno).
  - `NormalStrategy`: aceita qualquer criatura e só chama `attack`.
  - `AggressiveStrategy`: aceita só quem tem `TransformCapability` e faz transform, attack e revert.
  - `act` com uma criatura inválida lança uma **exceção própria** com mensagem clara.
  - A checagem usa `isinstance` com a **capacidade**, nunca com a classe concreta.
- `tournament.py`: uma única função `battle` que recebe uma lista de `(CreatureFactory, BattleStrategy)`, faz cada oponente enfrentar cada outro uma vez, aplica as estratégias e aborta o torneio no primeiro par inválido.

### Conceitos
- **Padrão Strategy:** encapsula um algoritmo (como lutar) em objetos intercambiáveis com a mesma interface. O código que usa a estratégia chama `act()` e não sabe qual algoritmo roda.
- **Composição em vez de herança:** o comportamento de luta não é herdado pela criatura; ele é *combinado* com ela no par `(fábrica, estratégia)`. A mesma criatura pode lutar de jeitos diferentes conforme a estratégia associada.
- **Checagem por capacidade:** `isinstance(c, TransformCapability)` pergunta "o que você sabe fazer?" e não "quem você é?". Funciona para qualquer criatura futura com essa capacidade.
- **Exceção personalizada:** uma classe derivada de `Exception` permite capturar exatamente esse erro (`except InvalidStrategyError`) sem engolir outros.
- **Todos contra todos (round-robin):** os laços `i` e `j = i + 1 ...` geram cada par uma vez só.
- **Pacotes que se importam:** `ex4` usa os tipos de `ex3`.

### Pergunta do subject
> *O código do torneio nunca verifica a qual família uma entidade pertence, mas cada uma luta de um jeito diferente. Para onde essa decisão foi movida, e o que isso te dá no dia em que uma nova capacidade for adicionada?*

**Resposta:** a decisão saiu do torneio e foi para as **estratégias**. Cada estratégia sabe duas coisas: quais criaturas aceita (`is_valid`, checando a capacidade) e como agir (`act`). O torneio só chama `strategy.act(creature)`. A escolha de qual comportamento usar foi feita antes, por quem montou a lista de oponentes, ao associar uma estratégia a cada fábrica.

O que isso te dá quando surgir uma capacidade nova (por exemplo, `FlyCapability`):
- você cria a capacidade em `ex3`, as criaturas que a têm, e uma `AerialStrategy` em `ex4` que checa `isinstance(c, FlyCapability)`;
- **`tournament.py` não muda nada.** Não há um `if/elif` por família ou capacidade para atualizar, nem risco de esquecer um caso;
- as estratégias existentes continuam funcionando, e uma criatura nova que tenha a capacidade de transformação já é aceita pela `AggressiveStrategy` sem alteração;
- cada estratégia pode ser testada isoladamente.

É o princípio aberto/fechado de novo: o sistema cresce por adição de classes, não por modificação de código que já funciona.

---

## Para a defesa (seção "Turn in")

O avaliador pode pedir para você estender o sistema ao vivo. O caminho de cada caso:

| Pedido | O que fazer | O que **não** muda |
|---|---|---|
| Novo tipo de dado | Nova subclasse de `DataProcessor` com `validate` e `ingest` e um `name` | `DataStream` |
| Novo formato de exportação | Nova classe com `process_output` (sem herança) | `DataStream`, `output_pipeline` |
| Nova família de criaturas | Novas criaturas + nova subclasse de `CreatureFactory`, expor a fábrica no `__init__.py` | `battle.py`, `tournament.py` |
| Nova capacidade | Nova ABC de capacidade que **não** herda de `Creature` + criaturas que a herdam | `Creature`, criaturas antigas |
| Nova estratégia | Nova subclasse de `BattleStrategy` checando a capacidade com `isinstance` | `tournament.py` |

Uma frase que resume o módulo: **a herança dá o reuso, o polimorfismo dá a especialização, e cada padrão (fábrica, capacidade, estratégia) existe para que adicionar algo novo seja escrever uma classe nova, não editar as antigas.**

---

## Anexo — Código do exercício 4

Estrutura (o `tournament.py` fica na raiz, ao lado de `ex3` e `ex4`):

```
ex4/__init__.py
ex4/strategy.py
tournament.py
```

### `ex4/strategy.py`

```python
from abc import ABC, abstractmethod

from ex3.capability import TransformCapability
from ex3.creature import Creature


class InvalidStrategyError(Exception):
    pass


class BattleStrategy(ABC):
    name: str = "Battle"

    @abstractmethod
    def is_valid(self, creature: Creature) -> bool:
        pass

    @abstractmethod
    def act(self, creature: Creature) -> None:
        pass

    def _invalid(self, creature: Creature) -> InvalidStrategyError:
        return InvalidStrategyError(
            f"Invalid Creature '{creature.name}' "
            f"for this {self.name.lower()} strategy"
        )


class NormalStrategy(BattleStrategy):
    name: str = "Normal"

    def is_valid(self, creature: Creature) -> bool:
        return isinstance(creature, Creature)

    def act(self, creature: Creature) -> None:
        if not self.is_valid(creature):
            raise self._invalid(creature)
        print(creature.attack())


class AggressiveStrategy(BattleStrategy):
    name: str = "Aggressive"

    def is_valid(self, creature: Creature) -> bool:
        return isinstance(creature, TransformCapability)

    def act(self, creature: Creature) -> None:
        if not isinstance(creature, TransformCapability):
            raise self._invalid(creature)
        print(creature.transform())
        print(creature.attack())
        print(creature.revert())
```

### `ex4/__init__.py`

```python
from .strategy import (
    AggressiveStrategy,
    BattleStrategy,
    InvalidStrategyError,
    NormalStrategy,
)

__all__ = [
    "AggressiveStrategy",
    "BattleStrategy",
    "InvalidStrategyError",
    "NormalStrategy",
]
```

### `tournament.py`

```python
from ex3 import CreatureFactory, FlameFactory, TransformCreatureFactory
from ex4 import (
    AggressiveStrategy,
    BattleStrategy,
    InvalidStrategyError,
    NormalStrategy,
)


def battle(opponents: list[tuple[CreatureFactory, BattleStrategy]]) -> None:
    fighters = [
        (factory.create_base(), strategy) for factory, strategy in opponents
    ]
    print("*** Tournament ***")
    print(f"{len(fighters)} opponents involved")
    try:
        for i in range(len(fighters)):
            for j in range(i + 1, len(fighters)):
                creature_a, strategy_a = fighters[i]
                creature_b, strategy_b = fighters[j]
                print("\n* Battle *")
                print(creature_a.describe())
                print(" vs.")
                print(creature_b.describe())
                print(" now fight!")
                strategy_a.act(creature_a)
                strategy_b.act(creature_b)
    except InvalidStrategyError as error:
        print(f"Battle error, aborting tournament: {error}")


def show_opponents(
    opponents: list[tuple[CreatureFactory, BattleStrategy]]
) -> None:
    labels = [
        f"({factory.create_base().name}+{strategy.name})"
        for factory, strategy in opponents
    ]
    print(" [ " + ", ".join(labels) + " ]")


def main() -> None:
    flame = FlameFactory()
    transform = TransformCreatureFactory()
    normal = NormalStrategy()
    aggressive = AggressiveStrategy()

    print("Tournament 0 (basic)")
    basic: list[tuple[CreatureFactory, BattleStrategy]] = [
        (flame, normal),
        (transform, aggressive),
    ]
    show_opponents(basic)
    battle(basic)

    print("\nTournament 1 (error)")
    error: list[tuple[CreatureFactory, BattleStrategy]] = [
        (transform, aggressive),
        (flame, aggressive),
    ]
    show_opponents(error)
    battle(error)


if __name__ == "__main__":
    main()
```

### Pontos que não são óbvios no código

- **Onde a decisão foi parar:** `battle` só chama `strategy.act(creature)` e nunca pergunta de que família é a criatura. Quem decide como lutar é a estratégia.
- **`isinstance` com a capacidade, não com a família:** `AggressiveStrategy` testa `TransformCapability`, nunca `Shiftling` ou `Morphagon`.
- **`isinstance` repetido em `AggressiveStrategy.act`:** chamar `self.is_valid()` validaria igual, mas o mypy não entende que um `bool` devolvido por outro método garante o tipo. Com o `isinstance` direto no `if`, ele sabe que `creature` tem `transform` e `revert`.
- **Exceção própria:** o `try` em `battle` captura só `InvalidStrategyError`, então outro erro inesperado não fica escondido.
- **"Cada um contra cada outro uma vez":** o laço `j` começa em `i + 1`, e assim cada par aparece uma única vez e ninguém luta contra si mesmo.
- **Abortar o torneio:** o `try` envolve os dois laços. A primeira estratégia inválida interrompe tudo, e por isso, no torneio 1, o Shiftling ainda age antes do erro do Flameling.
- **Imports entre pacotes:** `ex4` usa `from ex3.creature import ...` (import absoluto). Isso funciona porque você roda `python3 tournament.py` da raiz, onde as duas pastas estão visíveis.
