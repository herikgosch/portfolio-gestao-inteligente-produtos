# Regras analíticas do exemplo independente

## Contrato

A chave textual representa uma combinação de produto e derivação. Cada fotografia tem uma linha por chave, origem 60 ou 70, saldo disponível (pode ser negativo), flags booleanas de situação, quantidades não negativas de produção e compra e doze meses completos de demanda, do mais antigo ao mais recente. `null` representa mês desconhecido, não zero. O cenário não contém registros operacionais.

## Média histórica

Para cada janela, utiliza-se a média dos meses observados como referência inicial. Exige-se no mínimo dois meses observados em 6M e cinco em 12M. Se a média inicial for positiva, retêm-se meses com demanda >= 75% da média inicial e exige-se novamente o mínimo de meses. A referência é a média dos meses retidos. Se ambas as janelas forem válidas, utiliza-se a maior quando a diferença relativa ao 12M não ultrapassar 25%; caso contrário, 6M. Se apenas uma for válida, ela é usada. Nenhuma referência válida resulta em `null`. Trata-se de uma política sintética explícita: valores baixos podem significar sazonalidade ou outros fatores, não necessariamente ruptura.

## Cobertura e classificação

Saldo não positivo implica zero dias, mesmo sem histórico. Para saldo positivo, referência ausente ou zero implica revisão. As faixas 7/14/21/28 usam valores não arredondados; não há lacunas entre faixas. A cobertura de referência usa mês convencional de 30 dias.

## Priorização

Suspensão: ativo, habilitado para venda, não suspenso e cobertura de até 28 dias. O ranking demonstrativo usa tupla (precedência de reposição, cobertura crescente, demanda decrescente, chave). Precedência: processo, compra de PA (70), compra de MP (60), sem reposição identificada. Compra não implica reposição confirmada. A ordenação não equivale a uma ordem automática de suspensão.

Ativação: ativo, suspenso e saldo disponível positivo. A ordenação usa cobertura decrescente, demanda decrescente e chave. Sem demanda válida, revisão manual. Itens inativos não entram nos rankings. As duas listas são independentes.

## Limites

A demonstração não reproduz a fórmula de score interna, as regras específicas de ERP ou todas as decisões comerciais. Não infere disponibilidade de PA a partir de saldo de MP; não confunde estoque físico e saldo. As imagens não são resultados do motor.
