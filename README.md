# Interpretador de Estado

## Explorando uma nova categoria de aplicações para LLMs locais

### Documento de Pesquisa (Seed)

**Versão:** 0.1
**Status:** Hipótese em investigação

---

# Introdução

Nos últimos anos, modelos de linguagem passaram a ocupar um papel central em aplicações de software. Entretanto, a maioria das implementações segue um mesmo paradigma: o modelo atua como uma interface conversacional executando na nuvem.

Essa abordagem produz excelentes resultados, mas também limita a exploração de uma categoria potencialmente diferente de aplicações para modelos executando localmente.

Este documento propõe investigar uma hipótese alternativa.

Ao invés de utilizar um LLM como um chatbot, ele será tratado como uma camada de interpretação capaz de compreender o estado de sistemas físicos a partir de múltiplos sinais provenientes de sensores.

O objetivo não é substituir algoritmos determinísticos, mas preencher um espaço onde sistemas tradicionais normalmente dependem de milhares de regras explícitas ou da experiência acumulada de especialistas humanos.

---

# Hipótese

Modelos de linguagem pequenos (aproximadamente entre 3B e 8B parâmetros), executando integralmente em dispositivos locais, podem interpretar o estado operacional de equipamentos físicos a partir de conjuntos reduzidos de sinais resumidos, produzindo hipóteses úteis, justificáveis e operacionalmente relevantes.

Caso essa hipótese seja verdadeira, modelos locais deixam de competir com assistentes conversacionais em nuvem e passam a ocupar uma função completamente diferente dentro da arquitetura de sistemas embarcados.

---

# Mudança de Paradigma

Historicamente, sistemas embarcados seguem uma arquitetura baseada em regras.

```
Sensores
      ↓
Regras (IFs)
      ↓
Ação
```

Quanto maior a complexidade do equipamento, maior a quantidade de regras necessárias para representar todas as combinações possíveis de estados.

A proposta desta pesquisa substitui essa etapa de regras por uma camada de interpretação.

```
Sensores
      ↓
Processamento Tradicional
      ↓
Resumo Operacional
      ↓
Interpretador de Estado (LLM Local)
      ↓
Hipótese
      ↓
Operador Humano ou Sistema de Decisão
```

O modelo não controla o equipamento.

Ele interpreta o contexto operacional.

---

# Motivação

Muitos equipamentos modernos já possuem dezenas de sensores.

O desafio raramente está na coleta dos dados.

O desafio está em responder perguntas como:

* O que está acontecendo?
* Esse comportamento é esperado?
* Existe algum padrão incomum?
* Vale a pena investigar alguma falha?
* Os sinais disponíveis permitem uma conclusão confiável?

Atualmente essas respostas normalmente dependem de:

* sistemas especialistas extremamente complexos;
* milhares de regras manuais;
* profissionais altamente experientes.

Este trabalho busca investigar se modelos locais conseguem desempenhar esse papel de interpretação.

---

# Cenário Experimental

Será criada uma máquina fictícia exclusivamente para fins de pesquisa.

Essa decisão elimina qualquer dependência de conhecimento previamente presente no treinamento do modelo.

Toda a informação necessária será fornecida apenas durante a inferência.

O equipamento possuirá sensores como:

* temperatura
* vibração
* corrente elétrica
* pressão
* vazão
* RPM
* carga
* nível de ruído
* modo de operação
* horas desde a última manutenção

Será produzido também um manual técnico contendo:

* descrição do equipamento;
* funcionamento esperado;
* significado de cada sensor;
* modos de operação;
* modos de falha;
* relações conhecidas entre variáveis;
* histórico simplificado de manutenção.

---

# Fluxo Experimental

O equipamento produzirá continuamente telemetria.

Essa telemetria não será enviada diretamente ao modelo.

Antes disso, um componente tradicional resumirá a janela temporal em informações interpretáveis.

Exemplo:

* médias
* tendências
* desvios
* eventos relevantes
* alterações recentes
* contexto operacional

O modelo receberá apenas esse resumo.

Seu papel será produzir uma hipótese sobre o estado da máquina.

---

# Responsabilidade do Modelo

O modelo nunca tomará decisões diretamente.

Seu objetivo será exclusivamente interpretar.

Exemplos de saída:

* Operação normal.
* Indícios de desgaste progressivo.
* Possível sobrecarga.
* Falha provável em sensor.
* Sinais insuficientes para conclusão.
* Necessidade de investigação adicional.

Além da hipótese, deverá explicar quais evidências sustentam sua interpretação.

Sempre que apropriado, deverá reconhecer explicitamente incertezas.

---

# Questões de Pesquisa

O experimento pretende responder às seguintes perguntas.

## 1. Modelos pequenos conseguem interpretar um domínio estreito?

Até que ponto poucos bilhões de parâmetros são suficientes para compreender um universo operacional limitado?

---

## 2. Quanto conhecimento precisa existir no treinamento?

É suficiente fornecer documentação durante a inferência?

Ou será necessário algum grau de especialização adicional?

---

## 3. Qual estratégia oferece melhor desempenho?

Serão comparadas diferentes abordagens:

* apenas prompt;
* few-shot;
* RAG local;
* fine tuning leve;
* fine tuning completo.

---

## 4. Como a complexidade afeta o desempenho?

O equipamento começará simples.

Gradualmente serão adicionados:

* mais sensores;
* mais estados;
* sinais conflitantes;
* ruído;
* dados incompletos;
* eventos inesperados.

---

## 5. O modelo sabe lidar com incerteza?

Uma hipótese parcialmente correta acompanhada de uma justificativa consistente pode ser mais útil do que uma resposta excessivamente confiante.

A capacidade de reconhecer limitações faz parte da avaliação.

---

# Métricas

A avaliação considerará múltiplas dimensões.

## Técnicas

* precisão da hipótese;
* coerência da justificativa;
* estabilidade entre execuções;
* tempo de inferência;
* consumo de memória;
* consumo energético.

## Cognitivas

* capacidade de relacionar múltiplos sinais;
* reconhecimento de padrões;
* reconhecimento de incerteza;
* utilização correta do contexto disponível;
* ausência de alucinações relevantes.

---

# Evolução Esperada

Caso os resultados iniciais sejam positivos, a pesquisa poderá evoluir para equipamentos reais.

Exemplos potenciais incluem:

* motores elétricos;
* bombas hidráulicas;
* compressores;
* geradores;
* equipamentos agrícolas;
* sistemas automotivos;
* dispositivos médicos portáteis.

O objetivo não será substituir sistemas de controle existentes, mas adicionar uma camada semântica capaz de interpretar estados operacionais complexos.

---

# Visão de Longo Prazo

Este trabalho parte da hipótese de que a principal aplicação de modelos locais ainda não foi descoberta.

Assim como a planilha eletrônica definiu a utilidade do computador pessoal e o navegador definiu a utilidade da Internet, é possível que modelos locais encontrem sua aplicação dominante não como interfaces conversacionais, mas como interpretadores especializados do mundo físico.

Nesse cenário, o LLM deixa de ser um chatbot.

Passa a ser uma nova camada arquitetural entre sensores e sistemas de decisão.

---

# Pergunta Central

> É possível utilizar modelos de linguagem locais como interpretadores especializados de estado, capazes de substituir milhares de regras determinísticas por hipóteses contextualizadas sobre o comportamento de sistemas físicos?

Responder essa pergunta constitui o objetivo central desta pesquisa.
