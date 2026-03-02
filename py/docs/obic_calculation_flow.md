# OBIC calculation flow from `obic.R` and `obic_recommendations.R`

This diagram follows the actual wrapper flow in `obic_field()` and the recommendation flow in `obic_evalmeasure()` / `obic_recommendations()`.

Important note:
- `I_E_GW_NLEA`, `I_E_SW_NLEA`, `I_E_PEST`, and `I_E_GWR` are only created when `useClassicOBI = FALSE`.
- `I_E_GW_NRET` and `I_E_SW_NRET` are always created.

Conventions:
- `B_*` = field and crop context inputs
- `A_*` = lab analysis or field observation inputs
- `M_*` = management inputs
- `D_*` = derived intermediate variables
- `I_*` = indicators
- `S_*` = aggregated OBI scores

## 1. End-to-end calculation flow

```mermaid
flowchart LR

subgraph IN["Raw inputs"]
  B_LU["B_LU_BRP<br/>Crop history / BRP crop codes"]
  B_SOIL["B_SOILTYPE_AGR<br/>Agricultural soil type"]
  B_HELP["B_HELP_WENR<br/>Soil map code"]
  B_AER["B_AER_CBS<br/>Agricultural region"]
  B_GWL["B_GWL_CLASS<br/>Groundwater class"]
  B_GWLV["B_GWL_GLG / B_GWL_GHG / B_GWL_ZCRIT<br/>Groundwater levels and critical depth"]
  B_SC["B_SC_WENR<br/>Subsoil compaction risk class"]
  B_ENV["B_DRAIN / B_AREA_DROUGHT / B_FERT_NORM_FR<br/>Drainage, drought area, fertilization fraction"]
  A_SOM["A_SOM_LOI<br/>Organic matter"]
  A_TEX["A_CLAY_MI / A_SAND_MI / A_SILT_MI<br/>Texture"]
  A_PH["A_PH_CC<br/>pH in CaCl2"]
  A_N["A_N_RT / A_CN_FR / A_N_PMN<br/>Organic N, C:N ratio, PMN"]
  A_P["A_P_AL / A_P_CC / A_P_WA<br/>Phosphate measurements"]
  A_CEC["A_CEC_CO / A_CA_CO_PO / A_MG_CO_PO / A_K_CO_PO<br/>CEC and base saturation"]
  A_MET["A_K_CC / A_MG_CC / A_MN_CC / A_ZN_CC / A_CU_CC / A_S_RT<br/>Available nutrients and sulfur"]
  A_BCS["A_EW_BCS / A_SC_BCS / A_GS_BCS / A_P_BCS / A_C_BCS / A_RT_BCS / A_RD_BCS / A_SS_BCS / A_CC_BCS<br/>Visual soil assessment observations"]
  M_ALL["M_GREEN / M_NONBARE / M_EARLYCROP / M_SLEEPHOSE / M_DRAIN / M_DITCH / M_UNDERSEED / M_COMPOST / M_LIME / M_NONINVTILL / M_SSPM / M_SOLIDMANURE / M_STRAWRESIDUE / M_MECHWEEDS / M_PESTICIDES_DST<br/>Management measures"]
end

subgraph D["Derived variables (D_*)"]
  D_BDS["D_BDS<br/>Bulk density"]
  D_RD["D_RD<br/>Root depth"]
  D_OC["D_OC<br/>Organic carbon stock"]
  D_GA["D_GA<br/>Grassland age"]
  D_ROT["D_CP_*<br/>Crop rotation fractions<br/>(starch, potato, sugar beet, grass, maize, other, root crops, deep root crops)"]

  D_PHDELTA["D_PH_DELTA<br/>Distance from crop- and soil-specific optimum pH"]
  D_CEC["D_CEC<br/>Cation exchange capacity score input"]
  D_NLV["D_NLV<br/>Nitrogen supply level"]
  D_PBI["D_PBI<br/>Phosphate availability"]
  D_K["D_K<br/>Potassium availability"]
  D_SLV["D_SLV<br/>Sulfur supply level"]
  D_MG["D_MG<br/>Magnesium availability"]
  D_CU["D_CU<br/>Copper availability"]
  D_ZN["D_ZN<br/>Zinc availability"]

  D_SE["D_SE<br/>Sealing risk"]
  D_CR["D_CR<br/>Crumbleability"]
  D_WE["D_WE<br/>Wind erodibility"]
  D_AS["D_AS<br/>Aggregate stability"]
  D_WSIDS["D_WSI_DS<br/>Drought stress index"]
  D_WSIWS["D_WSI_WS<br/>Wetness stress index"]
  D_WRI["D_WRI<br/>Plant available water"]
  D_WRIWHC["D_WRI_WHC<br/>Water holding capacity<br/>(calculated but not used downstream here)"]
  D_WO["D_WO<br/>Workability"]

  D_PMN["D_PMN<br/>Potentially mineralizable nitrogen"]
  D_NGW["D_NGW<br/>N retention / leaching risk to groundwater"]
  D_NSW["D_NSW<br/>N retention / leaching risk to surface water"]

  D_SOMBAL["D_SOM_BAL<br/>Soil organic matter balance"]
  D_MAN["D_MAN<br/>Integrated management performance"]
  D_MSF["D_M_SOILFERTILITY<br/>Management for soil fertility"]
  D_MCL["D_M_CLIMATE<br/>Management for climate"]
  D_MWQ["D_M_WATERQUALITY<br/>Management for water quality"]
  D_MBD["D_M_BIODIVERSITY<br/>Management for biodiversity"]

  D_PSP["D_PSP<br/>Precipitation surplus period"]
  D_WRIK["D_WRI_K<br/>Permeability"]
  D_NLEAGW["D_NLEACH_GW<br/>Nitrogen efficiency for groundwater"]
  D_NLEASW["D_NLEACH_SW<br/>Nitrogen efficiency for surface water"]
  D_PEST["D_PESTICIDE<br/>Pesticide leaching risk"]
  D_BCS["D_BCS<br/>Integrated BodemConditieScore"]
  D_PCO["D_P_CO<br/>BCS-based compaction override"]
  D_PCEC["D_P_CEC<br/>BCS-based aggregate stability override"]
  D_RISKGWR["D_RISK_GWR<br/>Groundwater recharge risk"]
end

subgraph I["Indicators (I_*)"]
  I_CN["I_C_N<br/>Nitrogen indicator"]
  I_CP["I_C_P<br/>Phosphate indicator"]
  I_CK["I_C_K<br/>Potassium indicator"]
  I_CMG["I_C_MG<br/>Magnesium indicator"]
  I_CS["I_C_S<br/>Sulfur indicator"]
  I_CPH["I_C_PH<br/>pH indicator"]
  I_CCEC["I_C_CEC<br/>CEC indicator"]
  I_CCU["I_C_CU<br/>Copper indicator"]
  I_CZN["I_C_ZN<br/>Zinc indicator"]

  I_PCR["I_P_CR<br/>Crumbleability indicator"]
  I_PSE["I_P_SE<br/>Sealing indicator"]
  I_PDS["I_P_DS<br/>Drought stress indicator"]
  I_PWS["I_P_WS<br/>Wetness stress indicator"]
  I_PDU["I_P_DU<br/>Wind erodibility indicator"]
  I_PCO["I_P_CO<br/>Compaction indicator"]
  I_PWRI["I_P_WRI<br/>Water retention indicator"]
  I_PCEC["I_P_CEC<br/>Aggregate stability indicator"]
  I_PWO["I_P_WO<br/>Workability indicator"]

  I_BDI["I_B_DI<br/>Resistance indicator"]
  I_BSF["I_B_SF<br/>Soil life / PMN indicator"]
  I_BCS["I_BCS<br/>Visual soil assessment indicator"]

  I_IGM["I_M<br/>Integrated management indicator"]
  I_MSF["I_M_SOILFERTILITY<br/>Management-soil fertility indicator"]
  I_MCL["I_M_CLIMATE<br/>Management-climate indicator"]
  I_MWQ["I_M_WATERQUALITY<br/>Management-water quality indicator"]
  I_MBD["I_M_BIODIVERSITY<br/>Management-biodiversity indicator"]

  I_EGWNRET["I_E_GW_NRET<br/>Groundwater N retention indicator"]
  I_ESWNRET["I_E_SW_NRET<br/>Surface water N retention indicator"]
  I_EGWNLEA["I_E_GW_NLEA<br/>Groundwater N efficiency indicator"]
  I_ESWNLEA["I_E_SW_NLEA<br/>Surface water N efficiency indicator"]
  I_EPEST["I_E_PEST<br/>Pesticide leaching indicator"]
  I_EGWR["I_E_GWR<br/>Groundwater recharge indicator"]
end

subgraph S["Aggregated outputs"]
  WGT["weight.obic + crop category + peat/non-peat filter + indicator penalty for low values + year weighting"]
  S_CAT["S_C_OBI_A / S_P_OBI_A / S_B_OBI_A / S_E_OBI_A / S_M_OBI_A<br/>Category scores"]
  S_TOT["S_T_OBI_A<br/>Total OBI score"]
  NOTE_OUT["Output-only indicators<br/>I_BCS and I_M_* are returned but excluded from main score aggregation"]
end

B_SOIL --> D_BDS
A_SOM --> D_BDS

B_LU --> D_RD
B_LU --> D_GA
B_LU --> D_ROT

A_SOM --> D_OC
D_BDS --> D_OC
D_RD --> D_OC

B_LU --> D_PHDELTA
B_SOIL --> D_PHDELTA
A_SOM --> D_PHDELTA
A_TEX --> D_PHDELTA
A_PH --> D_PHDELTA
D_ROT --> D_PHDELTA

A_CEC --> D_CEC

B_LU --> D_NLV
B_SOIL --> D_NLV
A_N --> D_NLV
D_OC --> D_NLV
D_BDS --> D_NLV
D_GA --> D_NLV

B_LU --> D_PBI
A_P --> D_PBI

B_LU --> D_K
B_SOIL --> D_K
A_SOM --> D_K
A_TEX --> D_K
A_PH --> D_K
A_CEC --> D_K
A_MET --> D_K

B_LU --> D_SLV
B_SOIL --> D_SLV
B_AER --> D_SLV
A_SOM --> D_SLV
A_MET --> D_SLV
D_BDS --> D_SLV

B_LU --> D_MG
B_SOIL --> D_MG
A_SOM --> D_MG
A_TEX --> D_MG
A_PH --> D_MG
A_CEC --> D_MG
A_MET --> D_MG

B_LU --> D_CU
A_SOM --> D_CU
A_TEX --> D_CU
A_MET --> D_CU

B_LU --> D_ZN
B_SOIL --> D_ZN
A_PH --> D_ZN
A_MET --> D_ZN

A_SOM --> D_SE
A_TEX --> D_SE

A_SOM --> D_CR
A_TEX --> D_CR
A_PH --> D_CR

B_LU --> D_WE
A_TEX --> D_WE

B_SOIL --> D_AS
A_SOM --> D_AS
A_CEC --> D_AS

B_HELP --> D_WSIDS
B_LU --> D_WSIDS
B_GWL --> D_WSIDS

B_HELP --> D_WSIWS
B_LU --> D_WSIWS
B_GWL --> D_WSIWS

A_TEX --> D_WRI
A_SOM --> D_WRI
A_TEX --> D_WRIWHC
A_SOM --> D_WRIWHC

A_TEX --> D_WO
B_LU --> D_WO
B_SOIL --> D_WO
B_GWLV --> D_WO

B_LU --> D_PMN
B_SOIL --> D_PMN
A_N --> D_PMN

B_SOIL --> D_NGW
B_LU --> D_NGW
B_GWL --> D_NGW
D_NLV --> D_NGW
B_AER --> D_NGW

B_SOIL --> D_NSW
B_LU --> D_NSW
B_GWL --> D_NSW
D_NLV --> D_NSW
B_AER --> D_NSW

B_LU --> D_SOMBAL
A_SOM --> D_SOMBAL
A_P --> D_SOMBAL
M_ALL --> D_SOMBAL

A_SOM --> D_MAN
B_LU --> D_MAN
B_SOIL --> D_MAN
B_GWL --> D_MAN
D_SOMBAL --> D_MAN
D_ROT --> D_MAN
D_GA --> D_MAN
M_ALL --> D_MAN

A_SOM --> D_MSF
B_LU --> D_MSF
B_SOIL --> D_MSF
B_GWL --> D_MSF
D_SOMBAL --> D_MSF
D_ROT --> D_MSF
D_GA --> D_MSF
M_ALL --> D_MSF

A_SOM --> D_MCL
B_LU --> D_MCL
B_SOIL --> D_MCL
B_GWL --> D_MCL
D_SOMBAL --> D_MCL
D_ROT --> D_MCL
D_GA --> D_MCL
M_ALL --> D_MCL

A_SOM --> D_MWQ
B_LU --> D_MWQ
B_SOIL --> D_MWQ
B_GWL --> D_MWQ
D_SOMBAL --> D_MWQ
D_ROT --> D_MWQ
D_GA --> D_MWQ
M_ALL --> D_MWQ

A_SOM --> D_MBD
B_LU --> D_MBD
B_SOIL --> D_MBD
B_GWL --> D_MBD
D_SOMBAL --> D_MBD
D_ROT --> D_MBD
D_GA --> D_MBD
M_ALL --> D_MBD

B_LU --> D_PSP
M_ALL --> D_PSP

A_TEX --> D_WRIK
A_SOM --> D_WRIK

B_LU --> D_NLEAGW
B_SOIL --> D_NLEAGW
B_GWL --> D_NLEAGW
B_AER --> D_NLEAGW
A_SOM --> D_NLEAGW
A_TEX --> D_NLEAGW
D_PBI --> D_NLEAGW
D_K --> D_NLEAGW
D_PHDELTA --> D_NLEAGW
M_ALL --> D_NLEAGW
B_ENV --> D_NLEAGW

B_LU --> D_NLEASW
B_SOIL --> D_NLEASW
B_GWL --> D_NLEASW
B_AER --> D_NLEASW
A_SOM --> D_NLEASW
A_TEX --> D_NLEASW
D_PBI --> D_NLEASW
D_K --> D_NLEASW
D_PHDELTA --> D_NLEASW
M_ALL --> D_NLEASW
B_ENV --> D_NLEASW

B_SOIL --> D_PEST
A_SOM --> D_PEST
A_TEX --> D_PEST
D_PSP --> D_PEST
M_ALL --> D_PEST

B_LU --> D_BCS
B_SOIL --> D_BCS
A_SOM --> D_BCS
D_PHDELTA --> D_BCS
A_BCS --> D_BCS

A_BCS --> D_PCO
A_BCS --> D_PCEC

D_NLV --> I_CN
B_LU --> I_CN
D_PBI --> I_CP
D_K --> I_CK
B_LU --> I_CK
B_SOIL --> I_CK
A_SOM --> I_CK
D_MG --> I_CMG
B_LU --> I_CMG
B_SOIL --> I_CMG
D_SLV --> I_CS
B_LU --> I_CS
B_SOIL --> I_CS
B_AER --> I_CS
D_PHDELTA --> I_CPH
D_CEC --> I_CCEC
D_CU --> I_CCU
B_LU --> I_CCU
D_ZN --> I_CZN

D_CR --> I_PCR
B_LU --> I_PCR
D_SE --> I_PSE
B_LU --> I_PSE
D_WSIDS --> I_PDS
D_WSIWS --> I_PWS
D_WE --> I_PDU
B_SC --> I_PCO
D_WRI --> I_PWRI
D_AS --> I_PCEC
D_WO --> I_PWO
B_LU --> I_PWO

A_SOM --> I_BDI
D_PMN --> I_BSF
D_BCS --> I_BCS

D_PCO --> I_PCO
D_PCEC --> I_PCEC

D_MAN --> I_IGM
B_LU --> I_IGM
B_SOIL --> I_IGM

D_MSF --> I_MSF
B_LU --> I_MSF
B_SOIL --> I_MSF

D_MCL --> I_MCL
B_LU --> I_MCL
B_SOIL --> I_MCL

D_MWQ --> I_MWQ
B_LU --> I_MWQ
B_SOIL --> I_MWQ

D_MBD --> I_MBD
B_LU --> I_MBD
B_SOIL --> I_MBD

D_NGW --> I_EGWNRET
D_NSW --> I_ESWNRET

D_NLEAGW --> I_EGWNLEA
D_NLEASW --> I_ESWNLEA
D_PEST --> I_EPEST

B_LU --> D_RISKGWR
D_PSP --> D_RISKGWR
D_WRIK --> D_RISKGWR
B_ENV --> D_RISKGWR
B_GWL --> D_RISKGWR
D_SE --> D_RISKGWR
B_SC --> D_RISKGWR
D_PCO --> D_RISKGWR

D_RISKGWR --> I_EGWR
B_SOIL --> I_EGWR
B_GWL --> I_EGWR
B_ENV --> I_EGWR

I_CN --> WGT
I_CP --> WGT
I_CK --> WGT
I_CMG --> WGT
I_CS --> WGT
I_CPH --> WGT
I_CCEC --> WGT
I_CCU --> WGT
I_CZN --> WGT
I_PCR --> WGT
I_PSE --> WGT
I_PDS --> WGT
I_PWS --> WGT
I_PDU --> WGT
I_PCO --> WGT
I_PWRI --> WGT
I_PCEC --> WGT
I_PWO --> WGT
I_BDI --> WGT
I_BSF --> WGT
I_IGM --> WGT
I_EGWNRET --> WGT
I_ESWNRET --> WGT
I_EGWNLEA --> WGT
I_ESWNLEA --> WGT
I_EPEST --> WGT
I_EGWR --> WGT

WGT --> S_CAT
S_CAT --> S_TOT

I_BCS --> NOTE_OUT
I_MSF --> NOTE_OUT
I_MCL --> NOTE_OUT
I_MWQ --> NOTE_OUT
I_MBD --> NOTE_OUT
```

## 2. Recommendation flow

```mermaid
flowchart LR

subgraph R1["Input to recommendation engine"]
  SCORE["dt.score from obic_field()<br/>Most common B_LU_BRP + B_SOILTYPE_AGR + final indicators + score columns"]
end

subgraph R2["obic_evalmeasure()"]
  MELT["Keep only I_C_* / I_P_* / I_B_* indicators<br/>Melt to one row per indicator"]
  JOIN["Join with recom.obic using:<br/>indicator + crop measure sector + soil type"]
  THR["threshold = 1 when score <= measure threshold and score >= 0"]
  EFF["score.m = log(ncat + 1) * applicability * effect"]
  GRP["Aggregate by soil function group:<br/>chemical (M_S_C), physical (M_S_P), biological (M_S_B)"]
  FS["Create FS_M_S_C / FS_M_S_P / FS_M_S_B<br/>and TH_M_S_C / TH_M_S_P / TH_M_S_B per measure"]
end

subgraph R3["obic_recommendations()"]
  RC["Rank measures by FS_M_S_C, then m_order"]
  RP["Rank measures by FS_M_S_P, then m_order"]
  RB["Rank measures by FS_M_S_B, then m_order"]
  TOP["Take top 3 per group"]
  OUT["Return RM_C_1..3, RM_P_1..3, RM_B_1..3"]
  RULE1["If FS_* == 0: return M100<br/>(selected measure has no positive gain)"]
  RULE2["If TH_* == 0: return M0<br/>(no indicator is below threshold, so no advice)"]
end

SCORE --> MELT --> JOIN --> THR --> EFF --> GRP --> FS
FS --> RC
FS --> RP
FS --> RB
RC --> TOP
RP --> TOP
RB --> TOP
TOP --> OUT
RULE1 --> OUT
RULE2 --> OUT
```

## 3. Practical read-off

To see what is needed for a value:
- Start from the target node and follow arrows backward.
- Example: `S_T_OBI_A` depends on the weighted category scores, which depend on the weighted indicator set, which in turn depends on the relevant `D_*` variables and raw `A_*`, `B_*`, and `M_*` inputs.
- Example: `RM_P_1` depends on the physical indicator set (`I_P_*`) already present in `dt.score`, after `obic_evalmeasure()` aggregates the expected effect of each measure into `FS_M_S_P`.

Code basis:
- `obic_field()` flow: `R/obic.R`
- recommendation preprocessing and ranking: `R/obic_recommendations.R`
