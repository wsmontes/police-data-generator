A mesma lógica do projeto de energia, mas agora o domínio é **inteligência investigativa policial** — dados dispersos em sistemas de ocorrência, telecom, financeiro, registros de veículos, gestão territorial, etc.

Vou estruturar em 3 camadas:

1. **Como os dados costumam estar armazenados (tabelas reais nos sistemas policiais)**
2. **Quais deveriam estar juntas vs separadas**
3. **Quais joins/cruzamentos você vai precisar (isso aqui é o ouro pro DataWalk)**

---

# 🧱 1. COMO ISSO EXISTE NA VIDA REAL (TABELAS)

## 🧍‍♂️ 1.1 Pessoa (MASTER)

**Tabela: `person`**

* cpf (PK)
* nome
* data_nascimento
* sexo
* nome_mae
* endereco_residencial
* bairro_id
* renda_declarada
* is_target (interno — não exportado)

👉 Essa é a **tabela central de tudo** — suspeito, vítima, informante, laranja, todos convergem aqui

---

## 🎭 1.2 Papel da Pessoa na Investigação

**Tabela: `person_role`**

* role_id (PK)
* cpf (FK)
* investigation_id (FK)
* papel (suspeito / vítima / testemunha / informante / laranja / operador_logístico / alvo_mandado)
* data_vinculacao
* grau_confianca (A–F conforme DNISP)

👉 Uma pessoa pode ter múltiplos papéis em múltiplos inquéritos

---

## 🗣️ 1.3 Vulgo / Alias

**Tabela: `person_alias`**

* alias_id
* cpf (FK)
* vulgo
* fonte

---

# 🏢 NÚCLEO 2: ORGANIZAÇÕES

## 2.1 Organização Criminosa

**Tabela: `organization`**

* org_id (PK)
* nome
* tipo (facção / milícia / núcleo_local / empresa_fachada / ong_cobertura / provedor_clandestino)
* data_identificacao
* status (ativa / desarticulada / monitorada)
* territory_id (FK — área principal)

---

## 2.2 Membros da Organização

**Tabela: `organization_member`**

* member_id (PK)
* org_id (FK)
* cpf (FK)
* papel (lider / gerente / soldado / olheiro / contador / advogado / laranja)
* data_ingresso
* data_saida
* status (ativo / preso / foragido / morto)
* grau_confianca (A–F)

---

# 📱 NÚCLEO 3: TELECOM E DIGITAL

## 3.1 Linha Telefônica

**Tabela: `phone_line`**

* phone_id (PK)
* numero
* cpf_titular (FK)
* operadora
* data_ativacao
* status (ativa / cancelada / pré-pago / interceptada)
* is_prepaid

---

## 3.2 Dispositivo / Aparelho

**Tabela: `device`**

* device_id (PK)
* imei
* marca
* modelo
* cpf_portador (FK)

👉 Um IMEI pode ter múltiplos chips ao longo do tempo (link crucial)

---

## 3.3 Estação Rádio Base (ERB)

**Tabela: `cell_tower`**

* erb_id (PK)
* latitude
* longitude
* bairro_id (FK)
* operadora
* raio_cobertura_m

---

## 3.4 Registro de Chamadas (CDR)

**Tabela: `call_record`**

* cdr_id (PK)
* from_number (FK)
* to_number (FK)
* datetime_start
* duration_seconds
* tipo (voz / sms / dados)
* erb_id_origin (FK)
* erb_id_dest (FK)

👉 Altamente volumosa (milhões de linhas) — é a série temporal deste domínio

---

## 3.5 Dispositivo Apreendido

**Tabela: `device_seizure`**

* seizure_id (PK)
* device_id (FK)
* operation_id (FK)
* data_apreensao
* local
* conteudo_extraido (flag: sim/não)

---

# 💰 NÚCLEO 4: FINANCEIRO

## 4.1 Conta Bancária

**Tabela: `bank_account`**

* account_id (PK)
* cpf_cnpj (FK)
* banco
* agencia
* conta
* tipo (corrente / poupança / pagamento / digital)
* data_abertura
* status (ativa / bloqueada / encerrada)

---

## 4.2 Chave PIX

**Tabela: `pix_key`**

* pix_id (PK)
* chave
* tipo_chave (cpf / cnpj / email / telefone / aleatoria)
* cpf_cnpj (FK)
* account_id (FK)

---

## 4.3 Transação Financeira

**Tabela: `financial_transaction`**

* transaction_id (PK)
* from_account_id (FK)
* to_account_id (FK)
* valor
* data_hora
* tipo (pix / ted / doc / saque / deposito)
* descricao

👉 Equivalente ao meter_reading — é onde mora a análise de fluxo

---

## 4.4 Empresa

**Tabela: `company`**

* cnpj (PK)
* razao_social
* nome_fantasia
* cnae_principal
* capital_social
* porte (MEI / ME / EPP / MEDIO / GRANDE)
* situacao_cadastral (ativa / inapta / baixada / suspensa)
* data_abertura
* endereco
* bairro_id (FK)
* is_shell (interno — não exportado)

---

## 4.5 Quadro Societário (QSA)

**Tabela: `company_partner`**

* partner_id (PK)
* cnpj (FK)
* cpf (FK)
* nome
* qualificacao (sócio-administrador / sócio / procurador)
* percentual_participacao
* data_entrada

---

## 4.6 Alerta COAF / RIF

**Tabela: `suspicious_report`**

* rif_id (PK)
* cpf_cnpj
* account_id (FK)
* tipo_alerta (movimentacao_atipica / fracionamento / incompatibilidade_renda / conta_passagem)
* valor_total
* periodo_inicio
* periodo_fim
* data_comunicacao

---

# 🚗 NÚCLEO 5: MOBILIDADE E LOGÍSTICA

## 5.1 Veículo

**Tabela: `vehicle`**

* vehicle_id (PK)
* placa
* chassi
* marca
* modelo
* cor
* ano
* cpf_cnpj_proprietario (FK)
* situacao (regular / roubado / clonado / bloqueado)

---

## 5.2 Leitura LPR (câmeras de placa)

**Tabela: `lpr_reading`**

* lpr_id (PK)
* placa (FK)
* data_hora
* latitude
* longitude
* camera_id
* rodovia_ou_via

👉 Equivalente ao meter_reading — série temporal geoespacial

---

## 5.3 Carga / Mercadoria

**Tabela: `cargo`**

* cargo_id (PK)
* tipo_mercadoria
* peso_kg
* valor_estimado
* nota_fiscal
* cnpj_remetente (FK)
* cnpj_destinatario (FK)
* vehicle_id (FK)
* status (em_transito / entregue / roubada / apreendida)

---

## 5.4 Local / Ponto de Interesse

**Tabela: `location`**

* location_id (PK)
* tipo (deposito / ponto_transbordo / imovel_apoio / fabrica_clandestina / boca_de_fumo)
* endereco
* latitude
* longitude
* bairro_id (FK)
* org_id (FK — organização vinculada, se conhecida)

---

# 🗺️ NÚCLEO 6: TERRITÓRIO

## 6.1 Bairro / Comunidade

**Tabela: `territory`**

* territory_id (PK)
* nome
* tipo (bairro / comunidade / corredor_logístico / area_influencia)
* municipio
* zona (norte / sul / oeste / centro / baixada / niteroi_sao_goncalo)
* latitude_centro
* longitude_centro
* populacao_estimada
* renda_media

---

## 6.2 Controle Territorial

**Tabela: `territory_control`**

* control_id (PK)
* territory_id (FK)
* org_id (FK)
* data_inicio
* data_fim
* tipo_controle (dominante / disputado / coexistência)
* grau_confianca (A–F)

---

## 6.3 Unidade Policial

**Tabela: `police_unit`**

* unit_id (PK)
* nome
* tipo (batalhao_pm / delegacia / dp_especializada / divisao)
* territory_id (FK)
* endereco

---

# 🚨 NÚCLEO 7: EVENTOS

## 7.1 Registro de Ocorrência (RO)

**Tabela: `police_report`**

* ro_id (PK)
* numero_ro
* data_fato
* hora_fato
* data_registro
* tipo_crime (roubo_carga / trafico / homicidio / lavagem / porte_arma / receptacao / estelionato)
* local_fato
* latitude
* longitude
* bairro_id (FK)
* delegacia_id (FK)
* narrativa_resumida

👉 Equivale à tabela de inspeção no modelo de energia

---

## 7.2 Partes do RO

**Tabela: `police_report_party`**

* party_id (PK)
* ro_id (FK)
* cpf (FK)
* papel (autor / vítima / testemunha / conduzido)

---

## 7.3 Inquérito Policial

**Tabela: `investigation`**

* inquerito_id (PK)
* numero_procedimento
* ro_id (FK — RO originário)
* delegacia_id (FK)
* delegado_responsavel
* data_instauracao
* data_conclusao
* status (em_andamento / relatado / arquivado / remetido_justica)

---

## 7.4 Prisão

**Tabela: `arrest`**

* arrest_id (PK)
* cpf (FK)
* data_hora
* local
* tipo (flagrante / mandado_judicial / temporaria / preventiva)
* ro_id (FK)
* operation_id (FK — se ligado a operação)
* situacao (preso / solto_audiencia_custodia / solto_habeas_corpus / condenado)

---

## 7.5 Operação Policial

**Tabela: `operation`**

* operation_id (PK)
* nome_operacao
* data_inicio
* data_fim
* tipo (repressao / inteligencia / preventiva / interagencial)
* unidade_responsavel_id (FK)
* org_alvo_id (FK — organização-alvo)
* resultado_resumo

---

## 7.6 Apreensão

**Tabela: `seizure`**

* seizure_id (PK)
* operation_id (FK)
* ro_id (FK)
* tipo (droga / arma / munição / dinheiro / veículo / mercadoria / documento / dispositivo)
* descricao
* quantidade
* unidade
* valor_estimado
* data

---

## 7.7 Mandado

**Tabela: `warrant`**

* warrant_id (PK)
* tipo (busca_apreensao / prisao_preventiva / prisao_temporaria / conducao_coercitiva / quebra_sigilo_telefonico / quebra_sigilo_bancario)
* cpf_alvo (FK)
* inquerito_id (FK)
* data_expedição
* data_cumprimento
* status (pendente / cumprido / vencido / revogado)
* juizo

---

## 7.8 Interceptação Telefônica

**Tabela: `wiretap`**

* wiretap_id (PK)
* warrant_id (FK)
* phone_id (FK)
* data_inicio
* data_fim
* n_chamadas_interceptadas
* resumo_relevancia

---

# 📋 NÚCLEO 8: EVIDÊNCIA E GOVERNANÇA

## 8.1 Evidência

**Tabela: `evidence`**

* evidence_id (PK)
* tipo (documento / imagem / vídeo / áudio / objeto / digital)
* descricao
* ro_id (FK)
* operation_id (FK)
* data_coleta
* local_coleta
* classificacao_sigilo (ostensivo / reservado / confidencial / secreto)

---

## 8.2 Cadeia de Custódia

**Tabela: `chain_of_custody`**

* custody_id (PK)
* evidence_id (FK)
* etapa (coleta / transporte / armazenamento / analise / devolucao)
* responsavel
* data_hora
* local
* observacao

---

## 8.3 Avaliação de Fonte (DNISP / TAD)

**Tabela: `source_assessment`**

* assessment_id (PK)
* entidade_ref (genérico — cpf, org_id, phone_id, etc.)
* tipo_entidade (person / organization / phone / transaction / etc.)
* grau_idoneidade (A / B / C / D / E / F)
* grau_fidedignidade (1 / 2 / 3 / 4 / 5 / 6)
* avaliador
* data_avaliacao
* justificativa

---

## 8.4 Relatório de Inteligência

**Tabela: `intel_report`**

* report_id (PK)
* tipo (informacao / apreciacao / estimativa / relatorio_tecnico)
* classificacao_sigilo
* data_producao
* analista
* resumo
* inquerito_id (FK)
* operation_id (FK)

---

# 🧩 2. O QUE DEVERIA ESTAR JUNTO vs SEPARADO

## 🔗 Devem estar juntos (mesma tabela ou fortemente acoplados)

### ✔️ CDR + ERB

→ `call_record` já tem erb_id embutido

👉 porque:

* análise de co-localização sempre usa os dois juntos
* sem ERB o CDR perde a dimensão espacial

---

### ✔️ RO + partes

→ `police_report` + `police_report_party`

👉 essencial — RO sem partes é inútil para grafo

---

### ✔️ Transação + conta

→ `financial_transaction` já referencia `bank_account`

👉 análise de fluxo precisa do par sempre

---

### ✔️ Empresa + QSA

→ fortemente acoplados

👉 sem sócios, a empresa é um nó solto no grafo

---

## 🧱 Devem ficar separados

### ❌ Pessoa vs papel

* 1 pessoa pode ser suspeito em um caso e vítima em outro

---

### ❌ RO vs inquérito

* nem todo RO vira inquérito; naturezas diferentes (evento vs processo)

---

### ❌ Organização vs empresas

* 1 facção pode ter 4 empresas de fachada — relação N:N

---

### ❌ Telecom vs financeiro

* sistemas completamente diferentes na vida real (operadora vs banco)

---

### ❌ Veículo vs proprietário

* veículo modela ativo; pessoa modela agente — 1:N dinâmica

---

### ❌ Território vs controle territorial

* domínio muda com o tempo — precisa de versionamento

---

# 🔀 3. CRUZAMENTOS (ESSA É A PARTE MAIS IMPORTANTE)

Aqui é literalmente o que você vai implementar no DataWalk.

---

## 📱 3.1 CDR + ERB + RO (co-localização em cena de crime)

```sql
call_record
JOIN cell_tower ON erb_id
JOIN police_report ON (datetime ≈ data_fato AND erb.bairro_id = ro.bairro_id)
```

👉 lógica:

* quais telefones estavam na mesma ERB no momento do crime?
* é o equivalente ao "balanço por transformador" deste domínio
* descobre presença de suspeitos que ninguém apontou

---

## 💸 3.2 Grafo de fluxo financeiro (lavagem)

```sql
financial_transaction (self join por cadeia)
JOIN bank_account
JOIN company
JOIN company_partner
JOIN person
```

👉 precisa:

* caminho do dinheiro: conta A → conta B → conta C
* detectar padrão de pulverização (muitos PIX pequenos → 1 consolidação)
* detectar conta de passagem (recebe e transfere em < 24h)
* é o equivalente à "detecção de queda gradual" — buscar tendência no tempo

---

## 🚛 3.3 Veículo + LPR + roubo de carga

```sql
lpr_reading
JOIN vehicle
JOIN cargo (status = 'roubada')
JOIN police_report (tipo_crime = 'roubo_carga')
```

👉 padrão:

* mesmo veículo aparece em câmeras próximas a múltiplos roubos
* veículo de apoio (batedor) sempre no mesmo trecho 30 min antes do roubo
* relação com depósitos / pontos de transbordo conhecidos

---

## 🕸️ 3.4 Rede de beneficiário final (grafo societário + criminal)

```sql
person
JOIN company_partner
JOIN company
JOIN bank_account
JOIN financial_transaction
JOIN organization_member
```

👉 descobre:

* laranja: pessoa de baixa renda como sócia de empresa que movimenta milhões
* sócio oculto: mesmo CPF em 3+ empresas de fachada
* conexão facção → empresa → conta → ativo
* é o equivalente à "rede de fraude" do modelo de energia

---

## 🔫 3.5 Operação → Prisão → Telefone → CDR (expansão pós-prisão)

```sql
operation
JOIN arrest
JOIN person
JOIN phone_line
JOIN call_record
```

👉 lógica:

* prendeu alguém → quem ele ligava antes?
* descobre camadas da rede não alcançadas pela operação
* retroalimenta o ciclo: novos alvos, novos mandados

---

## 🗺️ 3.6 Timeline territorial (guerra de facções)

```sql
territory_control (timeline)
JOIN organization
JOIN police_report (por bairro, por tipo_crime)
JOIN arrest
```

👉 monta:

* sequência de eventos mostrando expansão ou disputa territorial
* correlação entre mudanças de controle e picos de violência
* equivale à "análise sazonal" do modelo de energia — tendência no tempo+espaço

---

## 📲 3.7 IMEI compartilhado (identidade oculta)

```sql
device
JOIN phone_line (por device_id, ao longo do tempo)
JOIN person
```

👉 padrão:

* mesmo IMEI, 3 chips diferentes → mesma pessoa operando
* chip de laranja no aparelho do líder
* equivale à "corrupção do leiturista" — entidade intermediária contamina a leitura

---

## 📡 3.8 Cluster de telefones (célula operacional)

```sql
call_record
JOIN cell_tower
GROUP BY erb_id, janela_temporal
```

👉 detecta:

* 4–5 telefones que co-ocorrem na mesma ERB repetidamente
* revela célula operacional mesmo sem escuta
* análise de co-presença → monta cluster antes de ter evidência direta

---

## 🧑‍💼 3.9 Detecção de laranjas (incompatibilidade patrimonial)

```sql
person (renda_declarada)
JOIN company_partner (percentual)
JOIN company (capital_social, movimentação)
JOIN bank_account
JOIN financial_transaction (volume)
```

👉 sinaliza:

* renda < 2 SM + sócio de empresa com capital > R$ 500k
* volume de transações incompatível com perfil
* é o equivalente ao "consumo vs carga declarada" — teórico vs real

---

## 🌐 3.10 Rede cross-domain (grafo completo)

```sql
person
JOIN organization_member
JOIN company_partner
JOIN vehicle (proprietário)
JOIN phone_line (titular)
JOIN call_record
JOIN police_report_party
JOIN arrest
```

👉 é o cruzamento final:

* mesma pessoa aparece como: sócio de empresa + dono de veículo suspeito + telefone em ERB de crime + preso em operação
* cada domínio isolado mostra pouco; juntos revelam o papel real na rede
* equivale à "anomalia por região rica" — sinais fracos que só fazem sentido juntos

---

# 🧠 4. COMO ISSO VIRA DATAWALK (INSIGHT IMPORTANTE)

No DataWalk você NÃO quer só tabelas.

Você quer:

### Entidades:

* Person (CPF)
* Organization
* Company (CNPJ)
* Phone Line
* Device (IMEI)
* Vehicle
* Bank Account
* Territory
* Police Report (RO)
* Investigation (Inquérito)
* Operation
* Evidence

---

### Links:

* MEMBER_OF (person → organization)
* PARTNER_IN (person → company)
* OWNER_OF (person → vehicle)
* HOLDER_OF (person → phone_line)
* USES_DEVICE (phone_line → device)
* ACCOUNT_OF (person/company → bank_account)
* TRANSFERRED_TO (account → account, via transaction)
* CALLED (phone → phone, via CDR)
* LOCATED_AT (phone → cell_tower, via CDR)
* CONTROLS (organization → territory)
* OCCURRED_IN (police_report → territory)
* PARTY_IN (person → police_report)
* ARRESTED_IN (person → operation)
* SEIZED_IN (device/vehicle → operation)
* DOCUMENTED_BY (evidence → police_report/operation)
* ASSESSED_BY (source_assessment → qualquer entidade)

---

### Métricas derivadas (super importante):

* volume financeiro por conta/período
* frequência de co-localização (ERB overlap score)
* centralidade de rede (degree, betweenness)
* score de incompatibilidade patrimonial
* reincidência criminal
* tempo médio entre eventos (velocidade da rede)
* grau de confiança agregado (TAD ponderado)
* cluster coefficient por célula operacional

---

# 💡 Insight final (o mais importante)

O valor aqui NÃO está nas tabelas.

Está nesses 3 tipos de cruzamento:

1. **Tempo + Espaço (CDR/ERB + evento → co-localização)**
2. **Fluxo financeiro (transação → cadeia → beneficiário final)**
3. **Rede (pessoa ↔ organização ↔ empresa ↔ telefone ↔ veículo)**

👉 Se você montar isso bem no DataWalk, você não só identifica o suspeito…
você descobre a **rede completa: quem financia, quem opera, quem lava, quem protege**.

---

# 🔧 5. PADRÕES DE FRAUDE / CRIME A INJETAR (equivalência com energia)

No modelo de energia tínhamos padrões injetados (gradual_drop, reader_corruption, electrician_collusion).
Aqui, os padrões equivalentes são:

| Padrão | Descrição | Detecção via |
|--------|-----------|-------------|
| **financial_layering** | Dinheiro passa por 3+ contas de passagem antes de chegar ao destino | Grafo de transações — profundidade > 3 e tempo < 48h |
| **pix_smurfing** | Valores pulverizados em dezenas de PIX < R$2k para fugir de alertas COAF | Agregação de valor por destino/período |
| **shell_company_ring** | Múltiplos CNPJs de fachada compartilham endereço/sócios, ligados a membros da org | QSA cruzado + endereço + org_member |
| **cargo_theft_cell** | Mesmo grupo de telefones + veículo de apoio aparece em múltiplos roubos | CDR co-localização + LPR + RO |
| **corrupt_officer** | Operações falham quando um determinado policial é informado (vazamento) | Correlação entre person_role(policial) em operação e resultado negativo |
| **sim_swap_identity** | Líder usa IMEI com chip de laranja para evitar interceptação | Device com múltiplos phone_line ao longo do tempo |
| **territorial_pressure** | Sequência de ROs + mudanças de territory_control → expansão de facção | Timeline de eventos + controle territorial |
| **recidivist_network** | Mesmos CPFs reaparecem em arrestos ligados à mesma organização | Arrest → person → organization_member — reincidência |

---

# 📐 6. REGRAS DE CONSISTÊNCIA (equivalência com Qx/Rx do modelo de energia)

| Regra | Descrição |
|-------|-----------|
| **Q1** | `arrest.tipo` ∈ {flagrante, mandado_judicial, temporaria, preventiva} — apenas 4 valores |
| **Q2** | Toda `person` exportada tem ≥ 1 vínculo (role, phone, account, vehicle ou company) — sem orfãos |
| **Q3** | `arrest.data_hora` ≥ `operation.data_inicio` — não pode prender antes da operação começar |
| **Q4** | Empresa de fachada (`is_shell=true`) tem `capital_social` incompatível com volume de transações |
| **Q5** | `warrant.data_cumprimento` ≥ `warrant.data_expedição` — ordem temporal respeitada |
| **Q6** | CDR entre dois números requer que ambos tenham `phone_line.status` ≠ cancelada na data |
| **R1** | `territory_control` não pode ter dois `org_id` com `tipo_controle=dominante` no mesmo período |
| **R2** | `wiretap` exige `warrant` com `tipo=quebra_sigilo_telefonico` e status cumprido |
| **R3** | Todo `territory` tem ≥ 1 `police_unit` atribuída |
| **R4** | `evidence` com `classificacao_sigilo ≠ ostensivo` tem ≥ 1 registro em `chain_of_custody` |
| **N1** | Nomes de facções/milícias usam nomenclatura real simplificada (CV, TCP, ADA, milícia_local_N) |
| **N2** | CPFs de laranjas têm `renda_declarada` < 3 SM mas são sócios de empresas com capital > R$ 200k |
| **N3** | Volume de CDR proporcional: pré-pagos geram ~30/dia; pós-pagos ~60/dia |

---

# 📦 7. VOLUMES E CONFIGURAÇÃO (config.yaml esperado)

```yaml
seed: 42
date_range:
  start: "2023-01-01"
  end: "2025-12-31"
output_dir: "./output"
output_format: "csv"

volumes:
  persons: 5000
  organizations: 15
  companies: 200
  phone_lines: 8000
  devices: 6000
  cell_towers: 300
  vehicles: 3000
  bank_accounts: 4000
  territories: 80
  police_units: 40
  police_reports: 10000
  investigations: 2000
  operations: 50
  arrests: 1500
  warrants: 800
  seizures: 600
  evidences: 3000

crime_network:
  target_rate: 0.08            # 8% das pessoas são alvos ativos
  organization_membership: 0.12 # 12% das pessoas ligadas a orgs
  multi_role_rate: 0.05         # 5% aparecem em múltiplos inquéritos
  laranja_rate: 0.03            # 3% são laranjas
  recidivist_rate: 0.15         # 15% dos presos são reincidentes

fraud_patterns:
  financial_layering_pct: 0.20        # 20% das transações suspeitas usam 3+ camadas
  pix_smurfing_pct: 0.15              # 15% dos alvos usam pulverização
  shell_company_ring_pct: 0.25        # 25% das empresas de fachada compartilham QSA
  cargo_theft_cell_pct: 0.10          # 10% dos roubos de carga são da mesma célula
  corrupt_officer_pct: 0.03           # 3% dos policiais no dataset são comprometidos
  sim_swap_pct: 0.08                  # 8% dos alvos trocam chip frequentemente

external:
  coaf_alert_rate: 0.06          # 6% das contas geram RIF
  coaf_target_boost: 3           # alvos têm 3× mais chance de alerta
  lpr_coverage: 0.40             # 40% dos veículos têm leituras LPR

territory:
  faction_count: 4               # número de facções grandes
  militia_count: 3               # número de grupos de milícia
  dispute_rate: 0.15             # 15% dos territórios estão em disputa

governance:
  tad_distribution:              # distribuição dos graus DNISP
    A1: 0.10
    B2: 0.30
    C3: 0.25
    D4: 0.15
    E5: 0.05
    F6: 0.15
```

---

# 🗂️ 8. ARQUIVOS DO GERADOR (mapeamento para módulos Python)

| Módulo | Tabelas | Dependências |
|--------|---------|-------------|
| `base.py` | — (classe base, helpers) | config.yaml |
| `static.py` | dados de referência (bairros RJ, tipos crime, operadoras, bancos) | — |
| `reference.py` | `territory`, `police_unit`, `cell_tower` | static.py |
| `people.py` | `person`, `person_alias`, `person_role` | base.py, static.py |
| `organizations.py` | `organization`, `organization_member` | people.py, reference.py |
| `telecom.py` | `phone_line`, `device`, `call_record`, `device_seizure` | people.py, reference.py |
| `financial.py` | `bank_account`, `pix_key`, `financial_transaction`, `suspicious_report` | people.py, companies.py |
| `companies.py` | `company`, `company_partner` | people.py, static.py |
| `vehicles.py` | `vehicle`, `lpr_reading`, `cargo` | people.py, companies.py, reference.py |
| `locations.py` | `location` | organizations.py, reference.py |
| `events.py` | `police_report`, `police_report_party`, `investigation`, `arrest`, `operation`, `seizure`, `warrant`, `wiretap` | people.py, organizations.py, reference.py |
| `evidence.py` | `evidence`, `chain_of_custody`, `source_assessment`, `intel_report` | events.py |
| `fraud_injection.py` | — (aplica padrões de crime sobre os dados gerados) | todos |
