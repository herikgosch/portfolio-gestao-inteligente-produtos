# Product Lifecycle Intelligence | Gestão Inteligente de Produtos

Estudo de caso de Business Intelligence aplicado à disponibilidade comercial de produtos. A solução combina cobertura de estoque, histórico de faturamento, sinais de reposição e mudanças de situação para apoiar decisões de suspensão temporária e reativação para venda.

**Formato:** arquitetura de referência, demonstrações visuais baseadas no layout de relatórios Power BI e um motor analítico independente em Python com dados sintéticos. Não são distribuídos o modelo corporativo, as consultas reais ou as bases de operação.

## Problema

Manter um produto habilitado para venda quando seu saldo não sustenta a demanda pode gerar pedidos sem atendimento. Por outro lado, manter suspenso um produto cuja disponibilidade já foi recuperada pode restringir vendas desnecessariamente. A decisão exige distinguir saldo disponível de estoque físico, entender a demanda histórica e consultar as evidências de reposição.

O objetivo é tornar a análise rastreável, priorizando os itens para avaliação humana, sem executar bloqueios ou liberações automaticamente.

## Demonstração visual

**Aviso — valores demonstrativos.** As três imagens a seguir são versões editadas por geração de imagem a partir de capturas do layout dos relatórios Power BI. A identidade visual, rótulos e vários identificadores foram mantidos. Quantidades e percentuais são ilustrativos; não foram recalculados pelo Power BI e podem não reconciliar com escalas, totais ou status. Não representam resultados operacionais nem saídas do exemplo Python. A divulgação da marca e dos identificadores remanescentes depende de autorização do titular.

### 1. Prioridade de suspensão — origem 60

![Demonstração de suspensão origem 60, valores ilustrativos](docs/images/01-suspensao-origem-60.png)

A visão acompanha itens classificados, reposição identificada, etapas de produção, saldo disponível, matéria-prima e pedidos de compra de componentes. A matriz permite analisar produto e derivação em ordem de prioridade. O relatório subsidia uma decisão comercial; não libera ordens de produção.

### 2. Prioridade de suspensão — origem 70

![Demonstração de suspensão origem 70, valores ilustrativos](docs/images/02-suspensao-origem-70.png)

A análise enfatiza ordens de compra de produtos acabados, saldo, cobertura, previsão de entrega e contexto de fornecimento nacional ou importado. A existência de uma compra é um sinal de reposição futura, não uma garantia de atendimento imediato.

### 3. Prioridade de ativação — origem 60

![Demonstração de ativação origem 60, valores ilustrativos](docs/images/03-ativacao-origem-60.png)

A visão complementar auxilia a avaliação de produtos para retorno à venda. A disponibilidade atual deve ser avaliada separadamente da reposição futura. A classificação por cobertura e a ordenação tornam explícita a prioridade de revisão.

## Arquitetura de referência

```mermaid
flowchart TD
    A[Estoque e saldo disponível] --> E[Integração e validação]
    B[Histórico de faturamento] --> E
    C[Produção e compras] --> E
    D[Cadastro e situação comercial] --> E
    E --> F[Modelo semântico e medidas DAX]
    F --> G[Cobertura e faixas de risco]
    F --> H[Sinais de reposição]
    G --> I[Ranking de suspensão e ativação]
    H --> I
    I --> J[Power BI - revisão humana]
    D --> K[Fotografias de situação]
    K --> L[Comparação e histórico]
    L --> M[Monitoramento e notificações]
```

SQL, Oracle, Python, Power BI, DAX e Microsoft Graph compõem o contexto tecnológico de referência. A implementação pública não acessa serviços externos: a análise e a comparação de fotografias são executadas somente sobre um JSON fictício. A integração com Graph e o agendamento são conceituais, não implementados aqui.

## Regras analíticas demonstrativas

### Cobertura e demanda histórica

A cobertura usa **saldo disponível**, não estoque físico bruto:

```text
cobertura em dias = saldo disponível / média mensal de demanda × 30
```

O exemplo usa doze meses completos, compara referências de 6 e 12 meses e reduz o peso de meses anormalmente baixos por exclusão explícita. Meses baixos são apenas indícios: sem evidência independente, não comprovam ruptura. A política detalhada está em [regras analíticas](docs/regras.md).

| Cobertura | Faixa |
|---|---|
| Saldo <= 0 | 0 dias |
| > 0 até 7 | Até 7 dias |
| > 7 até 14 | Até 14 dias |
| > 14 até 21 | Até 21 dias |
| > 21 até 28 | Até 28 dias |
| > 28 | Acima de 28 dias |
| Saldo positivo sem demanda válida | Sem referência — revisão |

### Suspensão e ativação

O universo demonstrativo de suspensão inclui produtos ativos, não suspensos e habilitados para venda, com cobertura de 0 a 28 dias. A ordem considera primeiro a situação de reposição, depois a cobertura crescente, a demanda decrescente e a chave textual para desempate. A origem 60 considera compra de MP; a origem 70, compra de PA; a presença de produção em andamento tem precedência.

Para ativação, são avaliados itens ativos e suspensos com saldo positivo. Maior cobertura recebe maior prioridade. Saldo positivo sem referência de demanda é enviado para revisão manual. Esta política de ordenação é uma alternativa demonstrativa, não uma cópia de um score empresarial.

### Histórico

A comparação de fotografias identifica mudanças de situação apenas para chaves presentes em ambos os períodos. Uma chave ausente não equivale a uma liberação. A data registra a observação da mudança, não necessariamente o instante em que ela ocorreu no ERP.

## Exemplo reproduzível

O cenário sintético contém 11 combinações de produto e derivação na fotografia atual. O resultado é:

| Grupo | Quantidade |
|---|---:|
| Candidatos à suspensão | 5 |
| Candidatos à ativação | 2 |
| Revisão por falta de referência | 1 |
| Demais itens fora dos critérios | 3 |

| Chave fictícia | Saldo | Cobertura | Reposição | Análise |
|---|---:|---:|---|---|
| 001-A | -5 | 0 | Em processo | Suspensão, rank 1 |
| 002-A | 20 | 6 | OC de PA | Suspensão, rank 2 |
| 003-B | 50 | 15 | OC de MP | Suspensão, rank 3 |
| 005-A | 200 | 60 | Sem reposição identificada | Ativação, rank 1 |
| 007-A | 8 | — | Sem reposição identificada | Revisão manual |

O histórico identifica uma suspensão e uma liberação observadas, além de uma inclusão e uma ausência, sem inferir transições a partir de chaves ausentes.

## Executar localmente

Python 3.11 ou 3.12, sem dependências externas. Na raiz do projeto:

```powershell
py -3.11 -m unittest discover -s tests -v
py -3.11 -m product_demo
```

Em Linux ou macOS, substitua `py -3.11` pelo executável Python correspondente. O comando imprime JSON com resultados analíticos e eventos de histórico; não modifica arquivos, cadastros ou sistemas. O GitHub Actions está configurado para executar a suíte e a demonstração em Python 3.11 e 3.12.

## Competências demonstradas

- Power BI e DAX: indicadores, segmentação, contexto de filtro, classificação e ranking.
- Python: cálculo determinístico, validação de entradas, comparação de fotografias e testes.
- SQL e engenharia de dados: arquitetura de integração e granularidade de produto × derivação.
- Gestão comercial: avaliação de disponibilidade, reposição e reativação.
- Governança: separação entre recomendação, decisão humana e observação histórica.

## Documentação complementar

- [Regras analíticas e limitações](docs/regras.md)
- [Modelagem e monitoramento](docs/modelagem.md)
- [Origem das imagens e critérios de publicação](docs/capturas.md)
- [Cenário fictício](examples/scenario.json)

## Limitações e segurança

O exemplo não reserva estoque, calcula datas reais de reposição ou modifica permissões de venda. A referência de demanda não é uma previsão estatística; sazonalidade, rupturas confirmadas, pedidos e substituição de insumos exigem análise adicional. Não inclui conectores Oracle/Graph, envio de e-mail, arquivo PBIX ou medidas DAX corporativas. Os números nas imagens não são evidência de desempenho nem correspondem ao cenário executável. Os identificadores e a marca visíveis não devem ser interpretados como fictícios; sua publicação exige autorização. Não há alegação de redução de perdas ou aumento de vendas sem evidência.
