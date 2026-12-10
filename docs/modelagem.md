# Modelagem e monitoramento

## Arquitetura conceitual

| Entidade | Granularidade | Uso |
|---|---|---|
| Produto | Produto × derivação | Chave, catálogo, situação e origem |
| Estoque | Produto × derivação × fotografia | Saldo disponível e estoque físico separados |
| Faturamento | Produto × derivação × período | Quantidade histórica e referência mensal |
| Processo produtivo | Ordem × etapa | Evidência de reposição, sem duplicar quantidades |
| Compra | Item de ordem de compra | Quantidade pendente e previsão |
| Estrutura de produto | Produto × componente | Relacionar matéria-prima quando aplicável |
| Histórico comercial | Produto × derivação × fotografia | Mudanças de situação observadas |

A dimensão produto deve filtrar fatos na granularidade correta. Em um modelo real, a ligação produto/componente e os relacionamentos com ordens exigem verificação de cardinalidade para evitar somas repetidas. Os indicadores de cobertura e ranking devem compartilhar filtros consistentes.

## Monitoramento

A comparação executável verifica chaves compartilhadas e identifica mudança do indicador de suspensão. Inclusões e ausências são listadas separadamente. A data de observação é explícita. Os resultados podem alimentar um fluxo posterior de auditoria e notificação.

Na arquitetura de referência, uma rotina agendada poderia consultar uma fonte autorizada, validar a fotografia, comparar com a última referência válida, gerar resumo e publicar ou notificar via serviço autorizado. O processo deve impedir dupla execução e registrar falhas sem avançar a referência incorretamente. Nenhuma dessas integrações externas está implementada neste repositório; a demonstração apenas calcula e imprime resultados locais.
