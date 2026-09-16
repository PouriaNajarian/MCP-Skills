---
name: mdia-feegow-api
description: Referência da API REST do Feegow (sistema de gestão de clínicas e consultórios). Use SEMPRE que a tarefa envolver a API do Feegow — integrar, consultar ou montar chamadas para endpoints de agendamentos, pacientes, profissionais, prontuário, financeiro, estoque, cartão de benefício, faturamento, bloqueios, funcionários, convênios, procedimentos, especialidades, propostas, laudos ou relatórios; construir o header de autenticação `x-access-token`; entender o formato de request/response (envelope `{
---

# API Feegow — Referência

Documentação estruturada da **API oficial do Feegow** (plataforma de gestão para
clínicas e consultórios), extraída da coleção Postman "Feegow API Oficial". Cada
endpoint tem um arquivo `.md` próprio com endpoint, descrição, parâmetros,
headers, corpo (quando POST) e exemplos de resposta reais **sanitizados** (dados
de pacientes trocados por fictícios).

Esta skill é uma **referência de consulta**: quando precisar montar uma chamada,
não invente campos — abra o arquivo do endpoint correspondente no índice abaixo e
use os parâmetros e o formato de payload documentados ali.

## Autenticação

Toda requisição precisa do token da licença no header:

```
x-access-token: <TOKEN_DA_LICENCA>
```

Não há tokens reais neste repositório (foram removidos de propósito). O usuário
fornece o token da própria licença. Em caso de dúvida sobre a chave, o suporte do
Feegow é a fonte oficial.

## Base URLs

Os arquivos de endpoint usam variáveis no estilo Postman (`{{prefix}}`, `{{local}}`).
Substitua pela URL do ambiente:

| Variável | URL | Ambiente |
|---|---|---|
| `{{prefix}}` | `https://api.feegow.com/v1/api` | Produção (v1) |
| `{{prefix_br}}` | `https://api.feegow.com.br/api` | Produção (BR) |
| `{{prefix_teste}}` | `https://api-teste.feegow.com/api` | Teste |
| `{{local}}` | `http://localhost:8000/api` | Local |

Exemplo real: `{{prefix}}/appoints/search?data_start=2024-05-06&data_end=2024-06-05`
→ `GET https://api.feegow.com/v1/api/appoints/search?...`

## Convenções da API

Entender estes padrões evita erros ao ler exemplos e montar chamadas:

- **Envelope de resposta:** o corpo de sucesso é `{"success": true, "content": ...}`,
  onde `content` é um objeto ou um array de objetos. Alguns endpoints usam
  `data` no lugar de `content` — confira sempre o exemplo do arquivo.
- **Formatos de data inconsistentes:** parâmetros de query costumam usar
  `yyyy-mm-dd`; várias respostas devolvem `dd-mm-yyyy` (e datas+hora como
  `yyyy-mm-dd HH:MM:SS`). Ao consumir, normalize; ao enviar, siga o formato pedido
  no arquivo do endpoint.
- **Dinheiro:** a API mistura centavos (agendamento, procedimento, repasse) e
  reais formatados como string em relatórios (ex.: `"1.526,00"`). Trate a
  conversão na camada de ingestão.
- **CPF/telefone em parâmetros:** normalmente numéricos, sem pontos/hífen
  (ex.: CPF com 11 dígitos). Veja o arquivo de cada endpoint.
- **Enums são endpoints:** status de agendamento, motivos, canais, tipos de
  procedimento, origens de paciente e status de proposta têm endpoints de
  listagem próprios — o conjunto de valores pode mudar; não hardcode.
- **Arquivos (laudo/upload):** trafegam em campo `*_base64` no corpo.
- **Hosts diferentes (multi-host / `baseOverride`):** a maioria dos endpoints usa
  `https://api.feegow.com/v1/api`, mas alguns apontam para hosts distintos — ex.:
  Cartão de Benefício em `https://cartao-beneficios.feegow.com/external`, e parte do
  Estoque/Financeiro em `https://core.feegow.com.br/financial2` (ou `core.feegow.com`).
  Sempre confira o host/URL no arquivo do endpoint em vez de assumir `api.feegow.com`.
- **Exemplos sanitizados:** nomes, e-mails, telefones e CPFs nos exemplos são
  fictícios (`Paciente Exemplo Um`, `paciente1@example.com`, `000.000.000-00`).
  A estrutura do JSON é fiel; só os valores pessoais foram trocados.

## Índice de endpoints

Abra o arquivo do recurso que a tarefa exige. Método HTTP no início de cada item.

### Agendamentos/
- GET  [Tipos de status](Agendamentos/Tipos%20de%20status.md)
- POST [Atualizar status](Agendamentos/Atualizar%20status.md)
- GET  [Listar motivos](Agendamentos/Listar%20motivos.md)
- GET  [Listar canais](Agendamentos/Listar%20canais.md)
- GET  [Listar agendamentos](Agendamentos/Listar%20agendamentos.md)
- GET  [Listar horários disponíveis](Agendamentos/Listar%20horários%20disponíveis.md)
- POST [Criar novo agendamento](Agendamentos/Criar%20novo%20agendamento.md)
- POST [Cancelar agendamento](Agendamentos/Cancelar%20agendamento.md)
- POST [Remarcar agendamento](Agendamentos/Remarcar%20agendamento.md)
- GET  [Gerar Posição na fila de atendimento](Agendamentos/Gerar%20Posição%20na%20fila%20de%20atendimento.md)
- GET  [Listar horários disponíveis V2](Agendamentos/Listar%20horários%20disponíveis%20V2.md)
- GET  [Buscar preços](Agendamentos/Buscar%20preços.md)

### Bloqueios/
- GET  [Listar bloqueios](Bloqueios/Listar%20bloqueios.md)

### Cartão de Benefício/
- GET  [Listagem de Contratos](Cartão%20de%20Benefício/Listagem%20de%20Contratos.md)
- POST [Criação da Contrato](Cartão%20de%20Benefício/Criação%20da%20Contrato.md)
- GET  [Listagem de Planos](Cartão%20de%20Benefício/Listagem%20de%20Planos.md)
- POST [Alteração da Contrato](Cartão%20de%20Benefício/Alteração%20da%20Contrato.md)
- POST [Alteração de Plano](Cartão%20de%20Benefício/Alteração%20de%20Plano.md)
- POST [Criação de Plano](Cartão%20de%20Benefício/Criação%20de%20Plano.md)

### Convênios/
- GET  [Listar convênios](Convênios/Listar%20convênios.md)

### Empresas/
- GET  [Listar unidades](Empresas/Listar%20unidades.md)
- GET  [Listar locais](Empresas/Listar%20locais.md)

### Especialidades/
- GET  [Listar especialidades](Especialidades/Listar%20especialidades.md)

### Estoque/
- POST [Inserir Produto](Estoque/Inserir%20Produto.md)
- POST [Entrada do Produtos](Estoque/Entrada%20do%20Produtos.md)
- POST [Movimentação de Produtos](Estoque/Movimentação%20de%20Produtos.md)
- POST [Saída de Produto](Estoque/Saída%20de%20Produto.md)
- POST [Localizações do Produto](Estoque/Localizações%20do%20Produto.md)
- POST [Obter Posição de Produtos](Estoque/Obter%20Posição%20de%20Produtos.md)
- POST [Obter Lista de Produtos](Estoque/Obter%20Lista%20de%20Produtos.md)

### Faturamento/
- GET  [Buscar Guia](Faturamento/Buscar%20Guia.md)
- PUT  [Editar Guia](Faturamento/Editar%20Guia.md)
- POST [Inserir Guia](Faturamento/Inserir%20Guia.md)

### Financeiro/
- GET  [Listar fornecedores](Financeiro/Listar%20fornecedores.md)
- GET  [Informações do fornecedor](Financeiro/Informações%20do%20fornecedor.md)
- POST [Associação de conta financeira](Financeiro/Associação%20de%20conta%20financeira.md)
- POST [Categoria financeira (Plano de contas)](Financeiro/Categoria%20financeira%20(Plano%20de%20contas).md)
- POST [Centros de Custos](Financeiro/Centros%20de%20Custos.md)
- GET  [Listar repasses de médicos](Financeiro/Listar%20repasses%20de%20médicos.md)
- GET  [Listar contas](Financeiro/Listar%20contas.md)
- POST [Obter Contas Correntes](Financeiro/Obter%20Contas%20Correntes.md)
- GET  [Obter invoice pelo número da nota fiscal](Financeiro/Obter%20invoice%20pelo%20número%20da%20nota%20fiscal.md)
- POST [Atualizar número de nota fiscal](Financeiro/Atualizar%20número%20de%20nota%20fiscal.md)
- GET  [Obter bandeiras de cartão de crédito](Financeiro/Obter%20bandeiras%20de%20cartão%20de%20crédito.md)
- DELETE [Remover Fatura](Financeiro/Remover%20Fatura.md)
- DELETE [Remover Pagamento](Financeiro/Remover%20Pagamento.md)
- POST [Pagamento de Conta](Financeiro/Pagamento%20de%20Conta.md)
- POST [Criar Invoice](Financeiro/Criar%20Invoice.md)
- POST [Criar Conta por Agendamento](Financeiro/Criar%20Conta%20por%20Agendamento.md)
- POST [Criação de Voucher](Financeiro/Criação%20de%20Voucher.md)
- PUT  [Atualização de Voucher](Financeiro/Atualização%20de%20Voucher.md)
- POST [Cancelamento de Voucher](Financeiro/Cancelamento%20de%20Voucher.md)
- GET  [listagem de Voucher](Financeiro/listagem%20de%20Voucher.md)
- GET  [Listagem de Vendas](Financeiro/Listagem%20de%20Vendas.md)
- GET  [Listagem de Tabelas Privadas](Financeiro/Listagem%20de%20Tabelas%20Privadas.md)
- GET  [DMED](Financeiro/DMED.md)
- POST [Pagar Agendamento](Financeiro/Pagar%20Agendamento.md)

### Funcionários/
- GET  [Listar funcionários](Funcionários/Listar%20funcionários.md)

### Laudos/
- GET  [Listar laudos](Laudos/Listar%20laudos.md)
- GET  [Buscar arquivo de laudos](Laudos/Buscar%20arquivo%20de%20laudos.md)
- POST [Registrar laudo](Laudos/Registrar%20laudo.md)
- GET  [Vsualizar laudo registrado](Laudos/Vsualizar%20laudo%20registrado.md)

### Pacientes/
- GET  [Buscar paciente](Pacientes/Buscar%20paciente.md)
- GET  [Listar pacientes](Pacientes/Listar%20pacientes.md)
- POST [Criar paciente](Pacientes/Criar%20paciente.md)
- POST [Editar paciente](Pacientes/Editar%20paciente.md)
- GET  [Listar origens](Pacientes/Listar%20origens.md)
- GET  [Listar dependentes do paciente](Pacientes/Listar%20dependentes%20do%20paciente.md)
- GET  [Listar tabelas particulares](Pacientes/Listar%20tabelas%20particulares.md)
- POST [Upload de arquivo para o prontuário do paciente](Pacientes/Upload%20de%20arquivo%20para%20o%20prontuário%20do%20paciente.md)
- GET  [Listar programas de saúde](Pacientes/Listar%20programas%20de%20saúde.md)
- GET  [Listar Pedidos de Exâmes](Pacientes/Listar%20Pedidos%20de%20Exâmes.md)
- GET  [Busca Telefone](Pacientes/Busca%20Telefone.md)
- GET  [Verificar Eligibilidade](Pacientes/Verificar%20Eligibilidade.md)

### Procedimentos/
- GET  [Listar procedimentos](Procedimentos/Listar%20procedimentos.md)
- GET  [Listar tipos](Procedimentos/Listar%20tipos.md)
- GET  [Listar Convênios do procedimento](Procedimentos/Listar%20Convênios%20do%20procedimento.md)
- GET  [Listar procedimentos importados franquia](Procedimentos/Listar%20procedimentos%20importados%20franquia.md)
- GET  [Listar pacotes](Procedimentos/Listar%20pacotes.md)
- GET  [Listar grupos](Procedimentos/Listar%20grupos.md)
- GET  [Listar procedimentos por profissional](Procedimentos/Listar%20procedimentos%20por%20profissional.md)
- GET  [Listar procedimentos por especialidade](Procedimentos/Listar%20procedimentos%20por%20especialidade.md)

### Profissionais/
- GET  [Listar profissionais](Profissionais/Listar%20profissionais.md)
- GET  [Informações e especialidades](Profissionais/Informações%20e%20especialidades.md)
- GET  [Convênios aceitos](Profissionais/Convênios%20aceitos.md)
- GET  [Agendamentos](Profissionais/Agendamentos.md)
- GET  [Agenda](Profissionais/Agenda.md)

### Propostas/
- GET  [Listar proposta por paciente](Propostas/Listar%20proposta%20por%20paciente.md)
- POST [Criar proposta](Propostas/Criar%20proposta.md)
- POST [Alterar o status da proposta](Propostas/Alterar%20o%20status%20da%20proposta.md)
- GET  [Listar URL de proposta por id](Propostas/Listar%20URL%20de%20proposta%20por%20id.md)
- GET  [Listar propostas por DATA](Propostas/Listar%20propostas%20por%20DATA.md)

### Prontuário/
- GET  [Listar prescrições](Prontuário/Listar%20prescrições.md)
- GET  [Listar prontuários](Prontuário/Listar%20prontuários.md)
- GET  [Obter timeline](Prontuário/Obter%20timeline.md)

### Relatórios/
- GET  [Listar relatórios](Relatórios/Listar%20relatórios.md)
- POST [Gerar relatório](Relatórios/Gerar%20relatório.md)

### Utilitários (raiz)
- GET  [API Status](API%20Status.md) — `{{prefix}}/status`
- GET  [Documentação](Documentação.md) — `{{prefix}}/documentation`
- [Autenticação (variáveis da coleção)](_AUTENTICACAO.md)
- [Índice completo original](_INDEX.md)

## Como responder pedidos comuns

- **"Como faço X no Feegow?"** → localize o recurso no índice, abra o `.md`, e
  responda com o método, a URL (trocando `{{prefix}}` pela base real), os
  parâmetros/corpo documentados e o header `x-access-token`.
- **"Monte o código da chamada"** → use o corpo/params exatos do arquivo; não
  adicione campos que não aparecem no exemplo sem sinalizar que são suposição.