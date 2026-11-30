# PrevIST São Caetano

Protótipo open source de triagem preventiva, apoio à localização de UBS e
previsão epidemiológica para o município de São Caetano do Sul.

## Executar

```powershell
py -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
py -m pip install -r requirements.txt
py -m streamlit run app.py
```

## Estrutura

- `app.py`: interface pública para triagem, localização e lista candidata de unidades CNES.
- `pages/2_Painel_de_gestao.py`: painel separado de demonstração para gestores.
- `src/`: carregamento de dados, modelo, UBS e conteúdo clínico.
- `src/public_data.py`: utilitários de validação de séries, ainda não conectados ao painel do MVP.
- `data/ubs_saocaetano_example.csv`: fixture sintética de testes, não usada como cadastro no app.
- `docs/fontes_dados_oficiais.md`: inventário de fontes públicas oficiais e viabilidade de integração.
- `decisions/DECISOES.md`: decisões pendentes e decisões provisórias do MVP.
- `architecture/previst_archimate.md`: visão inicial em camadas ArchiMate.

## Limitação PWA

Streamlit entrega uma interface web responsiva, mas não garante as capacidades
completas de PWA (manifesto de instalação, service worker e operação offline).
Para publicação PWA, o cliente web deverá ser implementado ou encapsulado com
uma camada PWA antes da versão pública.

## Regras importantes

- O protótipo não realiza diagnóstico, não substitui atendimento médico e não
  envia dados clínicos a serviços externos.
- Respostas da triagem não são armazenadas.
- Dados DATASUS/SINAN devem ser agregados e validados pela rede municipal.
- A lista CNES é apenas candidata e precisa de revisão municipal antes de ser
  apresentada como oficial. A data de atualização encontrada nos registros é
  exibida; o CNES não informa estoque nem confirma serviços disponíveis.
- O painel de gestão usa exclusivamente dados sintéticos. TABNET/DATASUS e IBGE
  não são consultados no MVP.
- A disponibilidade dos insumos em UBS só pode ser usada em produção após
  integração oficial com a Secretaria Municipal de Saúde.
- O modelo demonstrativo usa dados sintéticos até haver uma base municipal
  validada. Nunca apresente essa previsão como resultado epidemiológico real.
- A localização do dispositivo é solicitada pelo navegador e exige autorização
  explícita. Como alternativa, o usuário pode informar um endereço; ao buscar,
  ele é enviado ao Nominatim/OpenStreetMap para geocodificação aproximada e não
  é salvo em arquivo ou banco de dados pelo PrevIST. A localização do dispositivo
  é processada na sessão; parâmetros temporários usados na comunicação são
  removidos da barra de endereço, mas a retenção por logs do servidor deve ser
  verificada antes de uma publicação.
- O uso do Nominatim é limitado a consultas pontuais de demonstração. Antes de
  uma publicação de maior escala, deve-se avaliar um serviço de geocodificação
  aprovado para produção.
- Campos internos usados pela implementação podem permanecer em inglês, mas os
  rótulos apresentados ao cidadão e aos gestores devem ser em português.
