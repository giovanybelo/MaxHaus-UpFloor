# MaxHaus 81 I · UpFloor · UP-R00 — esboço de planta baixa (08/12/2026)

**Status:** esboço para conferência, não executivo. Nada do MainFloor foi alterado.

## Arquivos
- `UP-01_Planta_Upfloor` (.svg/.png/.pdf): planta do pavimento superior
- `UP-02_Sobreposicao_Main_Up`: MainFloor (COMPAT-PB R00) × UpFloor, alinhados pela escada
- `UP-03_Mapa_Mental`: claro × ambíguo × próximos passos
- `MaxHaus81_Upfloor_UP-R00_Esbocos.pdf`: as 3 pranchas juntas (A3)
- `MaxHaus81_Upfloor_UP-R00.dxf`: mm, **mesmas coordenadas do MainFloor/R100** (x oeste→leste, y sul→norte). Camadas `UP-*` e referências `REF-MAIN-*`
- `_fontes/`: `upfloor_r00.py` + `glb_boxes.json` (caixas do GLB Polycam)

## Fontes
- Scan Polycam "MaxHaus Upfloor" (captura 02/09/2026): GLB, CSV, PDF (Drive 01.1 Polycam)
- MainFloor COMPAT-PB R00 (escada `A-ESCADA`, claraboia `T-CLARAB`)
- 44 fotos de 07/12/2026 (Drive 03.1 Upfloor / 0.1 Real Images)

## Alinhamento (escada)
- O scan do Upfloor está **girado 180°** em relação ao MainFloor.
- Transformação: `X = 4000 − 1000·x_glb` ; `Y = 4770 + 1000·z_glb` (mm).
- Parede norte do hall da escada = parede 7,48–7,58 do MainFloor (0 cm); parede leste do hall = parede x 4,39–4,49 (0 cm).
- Conferências independentes: fachadas leste/oeste ±4 cm; norte magnético do scan girado = 126° do MainFloor.
- Diferença de 13 cm na fachada norte (9,51 × 9,38): conferir.

## Piscina
- A claraboia do MainFloor (1,92 × 3,00; x 5171–7091, y 4790–7791) é o fundo de vidro da piscina.
- Piscina desenhada como o contorno externo da moldura (2,16 × 3,24; x 5051–7211, y 4670–7911): **hipótese**. O scan não capturou a área da piscina/deck.
- Afastamentos resultantes: 0,61 até a fachada leste, 0,57 até o volume do banho, 0,68 até a mureta norte.
