# Arquitetura inicial — ArchiMate 5.9

## Motivação

- **Parte interessada:** cidadão, Secretaria Municipal de Saúde, CEPADI e UBS.
- **Objetivo:** antecipar demanda sazonal e reduzir barreiras para orientação/análise preventiva.
- **Resultado:** previsão validada, triagem anônima e encaminhamento claro.
- **Risco a controlar:** divulgação indevida de dados, estoque desatualizado e uso da IA como diagnóstico.

## Camada de Negócio

- Campanha pública com QR Code.
- Autoavaliação preventiva anônima.
- Orientação sobre janela de PEP.
- Localização de UBS.
- Planejamento de exames e medicamentos.
- Validação clínica e epidemiológica.

## Camada de Aplicação

- Aplicação PWA Web (conceitual; exigir recurso PWA dedicado).
- Assistente de triagem.
- Serviço de localização.
- Serviço de previsão.
- Painel analítico.
- Interface de atualização administrativa protegida.

## Camada de Tecnologia

- Python e Streamlit.
- Scikit-Learn e Pandas.
- DATASUS/SINAN e base municipal.
- Serviço de mapas.
- Hospedagem web e TLS.
- Controle de versões e pipeline CI.

## Relações essenciais

QR Code -> canal PWA -> triagem/localização.

Dados agregados -> processo de preparação -> modelo -> painel.

Painel -> decisão municipal -> estoque distribuído -> UBS.
