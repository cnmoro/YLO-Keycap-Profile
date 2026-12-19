# Validação geométrica do YLO

## Resultado

Os oito STLs passaram pelos testes de inserção e de curso contra as superfícies CAD de referência. Cada STL forma um único volume fechado. As cinco fileiras têm 15U cada e somam 61 posições.

| Verificação | Menor distância observada |
|---|---:|
| Cruz móvel do switch e interior do tubo | 0,025755 mm |
| Cruz móvel dos estabilizadores e respectivo tubo | 0,025755 mm |
| Tecla e carcaça do switch, duas orientações | 0,45 mm |
| Tecla e corpo fixo do estabilizador | 0,50 mm |
| Tecla e arame, modelo de rotação | 3,125 mm |
| Teclas vizinhas, limite inferior em planta | 1,05 mm |

Esses valores são distâncias entre as superfícies das malhas nominais. A precisão numérica serve para comparação entre versões. A retenção depende de atrito, interferência elástica e tolerâncias reais. **Uma impressão física ainda é necessária** para avaliar retenção e possíveis pontos de contato depois da fabricação.

- [Resumo por tamanho e hashes dos STLs](verification.json)
- [1.080 posições simuladas](motion.csv)
- [Fatiamento no Bambu Studio](slicing.csv)
- [Geometria de referência e licença](../references/README.md)

## Como o teste funciona

O [gerador](../src/generate.py) constrói a superfície e os tubos em milímetros. A cavidade tem profundidade de 4 mm, entrada alargada e uma redução gradual de seção. As quatro nervuras dos primeiros testes foram eliminadas. O teste de regressão confere os perfis circulares sob o teto e a concha central da peça de 1U.

O [verificador](../src/verify.py) usa python-fcl para calcular distâncias de triângulo a triângulo. O switch é o modelo PCB do KiSwitch. O curso de referência é o do [CHERRY MX Red](https://www.cherry.de/en-us/product/mx2a-red), com 4 mm de deslocamento total. A origem de altura é a face superior da PCB. O ajuste do STEP para o centro da grade é uma translação de apenas alguns micrômetros, sem redimensionamento.

1. **Inserção.** A base da tecla desce de 15,47 a 11,75 mm, com 94 posições separadas por 0,04 mm. A cruz tem 3,70 mm de altura. O plano de apoio a 11,75 mm é contato funcional. O teste inclui os triângulos que alcançam acima desse plano, com tolerância de 0,0001 mm para excluir as faces de assentamento. A folga mínima supera metade do passo amostrado, que é o maior deslocamento até a amostra mais próxima numa translação vertical.
2. **Pressão.** A tecla e as cruzes descem juntas de 0 a 4 mm em 41 posições. Testamos a carcaça nas orientações de 0° e 180°. A distância à carcaça supera metade do passo de 0,1 mm. O retorno percorre o mesmo caminho. O modelo representa o movimento rígido da tecla. A mola, o curso elétrico e as forças internas ficam fora do cálculo. A peça móvel interna sob o atuador é limitada pela flange do cursor, com pelo menos 2,2 mm de separação vertical em relação à tecla.
3. **Estabilizadores.** A barra usa centros a ±50 mm. As peças de 2U, 2.25U e 2.75U usam ±11,90 mm, de acordo com o [padrão de 23,8 mm](https://www.xemstudio.com/objects/cherry-mx-pcb-mount-stabilizers/). O modelo curto do KiSwitch tem centros a ±11,94 mm. Mantivemos a diferença de 0,04 mm por lado durante o teste. Os cursores acompanham a tecla. O arame gira em torno do eixo longo para reproduzir o deslocamento vertical na extremidade do braço. A cinemática do arame é uma aproximação.
4. **Layout.** Os limites externos medidos dos STLs são posicionados com passo de 19,05 mm. Comparamos os 1.830 pares de retângulos em planta. A área projetada fica dentro desses limites em todo o curso vertical, inclusive com teclas vizinhas em alturas diferentes.

O CSV usa milímetros. Em `insert`, a terceira coluna indica quanto falta para assentar. Em `press`, indica o deslocamento para baixo. Os campos das cruzes repetem a folga de assentamento durante o curso. Colunas vazias indicam medições que não se aplicam àquela fase ou largura. O visor usa uma malha simplificada para renderizar e lê a medição mais próxima do CSV.

## Limites da simulação

Os STEP do KiSwitch são referências comunitárias. O Open CASCADE triangula as peças com deflexão linear de 0,003 mm e angular de 0,075 rad. Algumas faces pequenas dos STEP não geram triângulos, e algumas malhas de referência têm bordas abertas. O teste mede as superfícies disponíveis. As malhas completas dos oito STLs YLO passaram nos testes de fechamento. A simulação não cobre todas as revisões de fabricante, flambagem da barra, jogo lateral, força fora do centro, acessórios da placa ou deformações do plástico.

Os oito arquivos foram fatiados separadamente com Bambu Lab A1, bico de 0,4 mm, Bambu PLA Basic, perfil High Quality de 0,08 mm e suportes desligados. Cada peça gerou 87 camadas. A checagem do CodeSculpt sinalizou parede fina próxima à cruz. O fatiamento confirma que o software gerou trajetórias, mas o desempenho das pontes e a precisão das paredes dependem da impressora.
