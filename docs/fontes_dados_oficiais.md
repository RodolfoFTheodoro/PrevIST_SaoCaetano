# Fontes públicas oficiais para o PrevIST

Este inventário reúne fontes oficiais relevantes para um estudo exploratório e
para futuras integrações do PrevIST. A existência de uma página pública não
significa que exista uma API estável nem que o dado seja apropriado para
decisões operacionais. A disponibilidade, a cobertura e a data de atualização
devem ser revalidadas antes de cada integração.

## Resumo de viabilidade

| Fonte | Dados úteis | Acesso e automação | Uso recomendado e limites |
|---|---|---|---|
| [API de Dados Abertos do Ministério da Saúde — CNES](https://apidadosabertos.saude.gov.br/v1/) | Cadastro de estabelecimentos, tipo, endereço, telefone e código CNES | API documentada; respostas JSON e CSV. [Consulta por município e tipo de unidade](https://apidadosabertos.saude.gov.br/cnes/estabelecimentos?codigo_municipio=354880&codigo_tipo_unidade=2&limit=1000). | **Integrada ao MVP como lista candidata**. A consulta testada retornou 16 unidades municipais do tipo `2`; duas tinham motivo de desativação e são excluídas. As 14 candidatas restantes indicavam `data_atualizacao=2025-09-03`. O código CNES municipal é `354880` (não o código IBGE `3548807`). A lista permanece pendente de revisão municipal; a data observada exige conferência de atualidade. O tipo `2` está descrito pela API como “Centro de Saúde/Unidade Básica”. |
| [TABNET/DATASUS — Sífilis adquirida](https://tabnet.datasus.gov.br/cgi/deftohtm.exe?sinannet/cnv/sifilisadquiridabr.def) | Notificações agregadas por município e período | Consulta tabular no navegador, com exportação; não foi confirmado endpoint REST estável. Automação por extração da interface pode quebrar se ela mudar. | **Fonte inicial para análise exploratória**, como já previsto em D16. Notificações não são incidência real, procura por testes, dispensação ou estoque. Dados podem atrasar e sofrer revisão. Registrar filtros, competência e data da extração. |
| [Transferência de Arquivos do DATASUS](https://datasus.saude.gov.br/transferencia-de-arquivos/) — SIA/SUS | Produção ambulatorial por procedimentos e estabelecimento, conforme arquivos disponíveis | Portal permite selecionar fonte, modalidade, tipo de arquivo, ano, mês e UF; os arquivos requerem processamento. Não foi confirmada API simples para consumo direto. | **Candidata para fase posterior**: pode ajudar a estudar produção de procedimentos se os códigos pertinentes a testes/atendimento forem validados. Produção registrada não equivale a demanda não atendida, nem a estoque. |
| [API de Localidades do IBGE — São Caetano do Sul](https://servicodados.ibge.gov.br/api/v1/localidades/municipios/3548807) e [SIDRA](https://apisidra.ibge.gov.br/) | Código e nome oficial do município; população e denominadores em tabelas do IBGE | API pública de localidades e API do SIDRA. A consulta de localidade do município foi confirmada; a série populacional e a tabela mais adequada ainda precisam ser escolhidas. | **Integração de apoio** para padronizar o município e calcular indicadores populacionais. Selecionar série, ano de referência e conceito (Censo ou estimativa) antes de calcular taxas. |
| [TABNET da Secretaria de Estado da Saúde de SP](https://tabnet.saude.sp.gov.br/) | Consultas estaduais de saúde disponíveis no portal | Portal de consulta; nesta verificação não foi confirmado contrato de API nem uma tabela específica de IST adequada à integração. | Útil para comparação estadual/regional após identificar tabela, definição e periodicidade. Não automatizar raspagem sem validar estabilidade e termos. |
| [Centro de Vigilância Epidemiológica de SP (CVE)](https://www.saude.sp.gov.br/cve-centro-de-vigilancia-epidemiologica-prof.-alexandre-vranjac/) | Alertas, informes e publicações epidemiológicas | Páginas e documentos oficiais, em geral publicações para leitura; não foi encontrada API de séries municipais de IST. | **Contexto e validação humana**, não fonte automática para alimentar previsões sem localizar uma série estruturada e documentada. |
| [SEADE — Estatísticas Vitais](https://estatisticasvitais.seade.gov.br/) | Nascidos vivos, óbitos e casamentos; cobertura dos municípios paulistas | Consulta oficial, atualizada mensalmente segundo a página. Não foi confirmada API pública documentada para esta aplicação. | **Contexto demográfico e mortalidade**, não substitui notificações de IST nem mede demanda assistencial. Verificar opção de exportação e nível de detalhe antes de automatizar. |
| [Prefeitura de São Caetano do Sul](https://www.saocaetanodosul.sp.gov.br/) e [Portal da Transparência](https://transparencia-saocaetanodosul.smarapd.com.br/#/) | Páginas de serviços, informações administrativas e financeiras | Não foi localizado, nesta pesquisa, catálogo público/API municipal confirmada para série de IST, atendimentos por UBS ou estoque. A plataforma de transparência é de terceiro e pode oferecer recursos próprios de consulta/exportação. | **Não tratar como fonte operacional até confirmar dataset, contrato e atualização.** Para dados de saúde, encaminhar pedido formal de dados agregados via canal municipal de acesso à informação/ouvidoria. |
| [PCDTs do Ministério da Saúde](https://www.gov.br/aids/pt-br/central-de-conteudo/pcdts) | Protocolos oficiais de IST, HIV, PEP e PrEP em documentos clínicos | Arquivos e páginas oficiais; não são séries epidemiológicas nem API de dados. | **Referência clínica versionada**, com revisão e aprovação da Secretaria Municipal de Saúde antes de publicação no aplicativo. Não ingerir/alterar automaticamente recomendações clínicas. |

## Fontes ainda não confirmadas

- O catálogo [Dados Abertos do Ministério da Saúde](https://dadosabertos.saude.gov.br/)
  não forneceu, nas buscas realizadas anteriormente, um conjunto pronto com
  notificações municipais de sífilis para consumo via API. A consulta TABNET
  continua sendo a referência pública identificada para a série exploratória;
  isso não prova que nunca haverá outro conjunto publicado.
- Não foi confirmada fonte pública municipal para estoque atual de PEP,
  preservativos ou testes por UBS, nem API de atendimentos agregados. Esses
  dados dependem de publicação ou autorização formal da Secretaria.
- Boletins, páginas e relatórios em PDF podem ser úteis como contexto, mas não
  devem ser raspados como se fossem uma base estruturada e estável.

## Plano de integração sugerido

1. **Cadastro de unidades:** a API CNES está integrada ao MVP como lista
   candidata, filtrada por município e tipo `2`. A Secretaria Municipal deve
   revisar e confirmar cada unidade antes que a lista seja considerada oficial.
   Não exibir disponibilidade de insumos com base no CNES.
2. **Indicadores exploratórios:** TABNET/DATASUS não está conectado ao MVP;
   o painel apresenta apenas demonstração sintética. Uma integração futura
   dependerá de decisão, exportação agregada e validação dos filtros.
3. **Denominadores:** IBGE não está conectado ao MVP; não calcular taxas com
   população municipal real. Uma integração futura deverá selecionar série,
   ano e conceito compatíveis.
4. **Produção assistencial:** só depois de validar códigos de procedimentos e
   granularidade do SIA/SUS, testar se a extração é consistente para município
   e estabelecimento.
5. **Dados municipais operacionais:** solicitar somente agregados necessários
   (por exemplo, mês e unidade), com dicionário de dados, periodicidade,
   responsável, regras para suprimir células pequenas e autorização para uso.
   Não solicitar nem armazenar dados identificáveis de pacientes para este
   propósito.

## Regras para automação no aplicativo

- Preferir API documentada ou arquivo oficial estruturado; não depender de
  raspagem de páginas interativas sem monitoramento e alternativa manual.
- Guardar junto a cada lote: fonte/URL, parâmetros da consulta, data de
  extração, período de referência, versão do esquema e validações executadas.
- Tratar atualizações como substituíveis: dados de vigilância podem ser
  revisados. Preservar a versão usada em cada análise para que resultados
  exploratórios sejam reproduzíveis.
- Identificar no painel as diferenças entre notificações, produção de
  procedimentos, atendimentos, dispensação e estoque.
- Até existir acordo e integração municipal validada, não exibir estoque real,
  previsão operacional por UBS ou recomendação clínica automatizada.

Este inventário registra as fontes e limitações. No MVP, o CNES é consultado
para montar uma lista candidata; TABNET/DATASUS e IBGE permanecem fora da
integração e são representados somente por dados sintéticos de demonstração.
