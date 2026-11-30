# Decisões pendentes da proposta

## Decisões já provisoriamente adotadas no MVP

| ID | Decisão provisória | Motivação |
|---|---|---|
| D01 | MVP completo em Streamlit | Permite validar triagem, mapa e painel rapidamente |
| D02 | Nenhum dado pessoal na triagem | Respostas não são vinculadas a identidade |
| D03 | Estoque UBS apenas simulado até integração oficial | Evita indicar insumos inexistentes |
| D04 | Modelo com dados sintéticos até validação de fonte | Impede apresentar forecast não validado como oficial |
| D05 | Triagem usa orientação preventiva, sem diagnóstico | Respeita limites clínicos e evita medicalização indevida |

## Decisões formalizadas

### D06 — Responsável pela validação clínica

- **Status:** Decidido
- **Responsável pela decisão:** Equipe PrevIST
- **Decisão:** A Secretaria Municipal de Saúde será formalmente responsável por validar e manter o conteúdo clínico publicado no MVP.
- **Processo de atualização:** Aprovação única antes do lançamento público.
- **Impacto:** Orientações sobre ISTs, PEP e encaminhamento clínico precisam receber aprovação formal antes da publicação.
- **Complemento obrigatório:** Manter o aviso de que o aplicativo não substitui diagnóstico, prescrição ou atendimento presencial.

### D07 — Funcionalidades públicas permitidas no MVP

- **Status:** Decidido
- **Responsável pela decisão:** Equipe PrevIST
- **Decisão:** No primeiro MVP público, a solução deverá oferecer orientação geral e busca por unidades candidatas, com origem CNES claramente informada e revisão municipal pendente.
- **Para casos recentes ou com sintomas:** encaminhar o usuário para UBS municipal ou pronto atendimento.
- **Agendamento ou reserva:** Habilitado como opção futura e sujeito à integração com o sistema municipal.
- **Não permitido antes da integração:** Indicar disponibilidade real de PEP, exames ou preservativos.

### D08 — Agendamento e reserva

- **Status:** Decidido
- **Responsável pela decisão:** Equipe PrevIST
- **Decisão:** Não haverá agendamento ou reserva no MVP público.
- **Dados de agendamento:** Nenhum dado pessoal; o agendamento não faz parte do MVP.
- **Confirmação:** Nenhuma confirmação automática.
- **Limite:** Qualquer integração futura dependerá de sistema oficial definido pela Prefeitura e avaliação de conformidade LGPD.

### D09 — Privacidade e telemetria

- **Status:** Decidido
- **Responsável pela decisão:** Equipe PrevIST
- **Respostas da triagem:** Podem ser guardadas somente de forma anonimizada e por prazo limitado.
- **Telemetria:** Contagem agregada de acessos sem identificadores persistentes.
- **Logs técnicos:** Retenção máxima de 30 dias.
- **Localização por endereço:** O usuário pode informar um endereço; ele só é enviado ao Nominatim/OpenStreetMap após ação explícita para obter uma posição aproximada e não é salvo em arquivo ou banco de dados pelo PrevIST.
- **Localização do dispositivo:** Solicitada somente com autorização do navegador e usada na sessão. A URL é limpa após o recebimento, mas a retenção desses parâmetros em logs da hospedagem precisa ser verificada antes de publicação.
- **Situação atual do código:** A versão atual não persiste respostas nem gera telemetria; a implementação dependerá de infraestrutura aprovada pela Prefeitura e da definição do prazo de retenção das respostas.
- **Necessário antes da ativação:** Política de privacidade, base legal, finalidade, prazo de retenção, localização de dados e minimização dos campos coletados.

### D10 — Hospedagem e operação

- **Status:** Decidido
- **Responsável pela decisão:** Equipe PrevIST
- **Hospedagem inicial:** Temporária, destinada à demonstração do MVP.
- **Painel gestor:** Público nesta fase demonstrativa.
- **Limite de segurança:** O painel público não poderá apresentar dados municipais reais, pessoais ou confidenciais até haver autenticação individual e infraestrutura aprovada.
- **Domínio:** A ser definido após aprovação.
- **Próxima decisão:** Definir hospedagem definitiva somente após validação pela Secretaria Municipal de Saúde e USCS.

### D11 — Dados epidemiológicos e previsão

- **Status:** Decidido
- **Responsável pela decisão:** Equipe PrevIST
- **Fonte preferida:** Combinação de DATASUS/SINAN público e base agregada da Prefeitura.
- **Horizonte operacional:** Nenhuma previsão epidemiológica será usada para decisões municipais até validação formal.
- **Estudo exploratório:** Permitido com dados agregados públicos, identificando fonte, período, data de extração e limitações.
- **Situação atual do código:** O MVP não consulta DATASUS/SINAN nem IBGE; o painel exibe somente dados sintéticos identificados.
- **Critérios antes de uso operacional:** qualidade da série, histórico mínimo, validação temporal, métricas de erro, revisão epidemiológica e registro de fonte e limitação.

### D16 — Análise inicial com dados públicos

- **Status:** Decidido
- **Responsável pela decisão:** Equipe PrevIST
- **Fonte potencial para estudo futuro:** TABNET/DATASUS, notificações agregadas de Sífilis Adquirida por município de residência e mês de notificação.
- **Método demonstrativo:** Referência sazonal simples pelo mesmo mês do ano anterior, com validação retrospectiva quando houver histórico suficiente.
- **Uso no MVP:** Dados sintéticos; nenhuma série real do TABNET/DATASUS ou população do IBGE será carregada no painel.
- **Uso futuro:** Estudo exploratório de notificações agregadas, sem orientar estoque, atendimento, diagnóstico ou decisões por UBS, após nova decisão e validação.
- **Formato futuro:** Se aprovado, CSV com `periodo` (`AAAA-MM`) e `notificacoes`, agregado e sem identificadores pessoais.
- **Limitações:** Notificação não equivale à incidência real, demanda por testes ou consumo/estoque de PEP; dados podem estar atrasados ou ser revisados.
- **Nota da fonte consultada:** A página do TABNET informava registros até junho de 2025, atualização em 30/06/2025 e dados sujeitos a revisão; conferir a nota exibida no momento de cada extração.
- **Fonte consultada:** https://tabnet.datasus.gov.br/cgi/deftohtm.exe?sinannet/cnv/sifilisadquiridabr.def

### D12 — UBS e disponibilidade de insumos

- **Status:** Decidido
- **Responsável pela decisão:** Equipe PrevIST
- **Cadastro de unidades:** Consultar o CNES para compor uma lista candidata de unidades municipais do tipo Centro de Saúde/UBS. A lista permanece identificada como pendente de revisão municipal e não será apresentada como oficial antes da validação da Prefeitura.
- **Disponibilidade no MVP:** Não mostrar estoque real de PEP, exames ou preservativos.
- **Atualização futura:** Diária, após integração oficial e definição da fonte operacional.
- **Situação atual do código:** O app consulta o CNES e apresenta nome, endereço, telefone cadastrado e data de atualização como candidatos; não apresenta disponibilidade de serviços ou estoque.

### D13 — QR Code e distribuição

- **Status:** Decidido
- **Responsável pela decisão:** Equipe PrevIST
- **Destino inicial:** Hospedagem temporária destinada à demonstração do MVP.
- **Formato:** Link direto fixo, sem redirecionamento administrativo.
- **Fallback:** Telefone ou central municipal.
- **Limite:** Antes da distribuição física, o endereço definitivo e a responsividade devem ser validados.
- **Risco conhecido:** Uma URL temporária não deve ser usada em materiais permanentes sem plano de migração.

### D14 — Plano piloto de distribuição

- **Status:** Parcialmente decidido
- **Locais prioritários:** Modelo combinado para UBS, eventos e canais digitais.
- **Responsável pela impressão:** A definir formalmente em plano operacional.
- **Validade dos materiais:** Campanha sazonal com substituição.
- **Ações pendentes:**
  1. Aprovar locais participantes.
  2. Definir responsável por arte, impressão e reposição.
  3. Definir período de piloto.
  4. Definir canal de suporte e contingência.
  5. Criar procedimento para substituir links ou materiais quando necessário.

### D15 — Tecnologia e PWA

- **Status:** Decidido
- **Responsável pela decisão:** Equipe PrevIST
- **Piloto:** Interface responsiva em Streamlit.
- **Offline:** Não necessário no piloto.
- **Instalação:** Não oferecer botão de instalação no MVP atual.
- **Limite:** Streamlit não deve ser anunciado como PWA completo até existir manifesto, service worker e recursos offline validados.

## Decisões que dependem da USCS e da Prefeitura

### Governança e responsabilidade clínica

1. Quem responde pela atualização dos protocolos PCDT?
2. Qual canal formal substitui ou complementa o atendimento presencial?
3. Há supervisão jurídica/ética para publicação do assistente?

### Dados epidemiológicos

1. Qual unidade temporal e geográfica mínima é adequada ao modelo?
2. Qual nível de erro e quais métricas tornam o modelo utilizável?
3. Qual horizonte preditivo deve ser divulgado quando os dados forem validados?
4. Quem valida o modelo antes de cada publicação sazonal?

### UBS e insumos

1. Existe API, planilha controlada ou integração com prontuário para estoque?
2. Quem atualiza cada item: UBS, CEPADI ou Coordenação Municipal?
3. Qualidade de dados do campo de estoque é suficiente para tempo real?
4. Qual é o intervalo de atualização: tempo real, diário ou operacional?
5. Qual regra evita expor insuficiência de estoque ou criar filas?

### Privacidade e telemetria

1. Pode haver contagem agregada de acessos sem identificadores?
2. Quais logs técnicos são retidos e por quanto tempo?
3. Onde o aplicativo será hospedado e qual o encarregado LGPD?
4. Acesso é inteiramente público ou exige autenticação apenas no painel gestor?

### Tecnologia e operação

1. Streamlit é suficiente ou a PWA exige Next.js/Flask/etc.?
2. Onde o aplicativo será publicado?
3. Quem fará manutenção, monitoramento e atualização de dependências?
4. Como distribuir o QR Code e manter seu destino atualizado?
5. Qual solução de autenticação e controle de acesso será aprovada?

## Semáforo de prontidão

- **Verde:** triagem informativa, mapa demonstrativo, painel com dados explicitamente sintéticos.
- **Amarelo:** previsão clínica ou epidemiológica baseada em dados públicos não validados.
- **Vermelho:** divulgar estoque real sem integração oficial, diagnóstico individual ou PEP como prescrição.
