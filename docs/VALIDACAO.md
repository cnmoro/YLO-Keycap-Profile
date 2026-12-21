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

## Barra de 6,25U

O [teste da barra](../src/spacebar_fit.py) compara o mesmo STL com dois estabilizadores. Em ambos os casos, os dois cursores acompanham a tecla, e o arame gira. A barra assenta no plano dos ombros das cruzes de cada STEP. Mantivemos as dimensões e o espaçamento de cada montagem. O retorno rígido passa pelas mesmas 41 posições da descida.

O [CIDOO QK61 V2](https://cidootech.com/products/cidoo-qk61-v2) usa estabilizadores presos à plate. A ficha do switch original Pearl White especifica curso de 3,6 ± 0,2 mm. A montagem de koktoh representa esse tipo de fixação. As dimensões exatas das guias do CIDOO são desconhecidas.

| Curso | Menor distância da barra à carcaça de [koktoh](spacebar-plate.json) | Menor distância da barra à carcaça do [KiSwitch](spacebar-fit.json) |
|---:|---:|---:|
| 3,4 mm | 0,478 mm | 1,10 mm |
| 3,6 mm | 0,478 mm | 0,90 mm |
| 3,8 mm | 0,446 mm | 0,70 mm |
| 4,0 mm | 0,401 mm | 0,50 mm |

Nenhuma das referências indica colisão nominal da tecla com as carcaças ou o arame. Como teste independente, elevar apenas as carcaças em 0,50 mm com a barra já pressionada 4 mm leva ao contato nos dois modelos.

**Desalinhamento.** Com as cruzes inicialmente centradas nas guias, variamos sua posição relativa aos encaixes em um eixo por vez até o primeiro contato. Para o conjunto de plate, o deslocamento ao longo da barra é de cerca de 0,062 mm por lado. No sentido frente–trás é de 0,076 mm. No KiSwitch os valores são 0,069 e 0,026 mm. Os pares no JSON trazem os módulos nas direções negativa e positiva, nessa ordem.

Esse primeiro contato não determina o travamento. A cruz e a barra se movem juntas. Se a barra impressa encurta ou empena, a montagem pode empurrar um cursor contra a guia e aumentar o atrito. No KiSwitch, o cursor isolado no fim do curso de 4 mm ainda pode transladar 0,40 e 0,20 mm em X até encostar na carcaça. No STEP de plate, há faces internas coincidentes entre cursor e guia. Marcamos essas medições como `null`. A simulação não calcula atrito, pré-carga, força da mola ou velocidade de retorno.

### Fatiamento em pé a 0,20 mm

Com a borda traseira na mesa, a altura de camada determina a abertura de um dos braços da cruz. Comparamos o mesmo STL de 6,25U no Bambu Studio, A1 mini, bico de 0,4 mm, PLA a 205 °C, parede externa primeiro e Arachne a 70%. Nos dois encaixes laterais, amostramos o material previsto no G-code a ±1,90 mm do centro de cada cruz e a 0,50, 1,00, 1,80, 2,60 e 3,30 mm de profundidade.

| Camadas da peça | Limites da abertura no eixo Z da impressora | Abertura prevista |
|---|---:|---:|
| 90 de 0,20 mm | 8,40 a 9,60 mm | 1,20 mm |
| 87 de 0,20 mm e 4 de 0,15 mm | 8,30 a 9,70 mm | 1,40 mm |

No segundo teste, as camadas **2, 3, 90 e 91** têm 0,15 mm. A primeira e as demais têm 0,20 mm. Os números contam apenas camadas da peça e excluem planos exclusivos do suporte. A altura total continua em 18 mm. O perfil variável do objeto salvo pelo Bambu Studio foi o seguinte.

```text
object_id=1|0.000000;0.200000;0.200000;0.200000;0.210000;0.150000;0.410000;0.150000;0.480000;0.200000;17.600000;0.200000;17.680000;0.150000;18.000000;0.150000
```

O braço do KiSwitch mede 1,30 mm nas amostras a ±1,90 mm. O braço da referência de plate é mais curto e mede 1,20 mm de espessura na região reta, a ±1,30 mm do centro. Nessa segunda posição as aberturas previstas também são de 1,20 e 1,40 mm. Portanto, no fatiamento fixo há interferência teórica no primeiro caso e falta de margem no segundo. A largura real depende também de fluxo, pontes e contração. É preciso testar o retorno físico sem forçar o encaixe.

### Teste físico e perfil B-MX

Imprimimos a barra de 6,25U em pé com PLA preto a 205 °C, bico de 0,4 mm e mesa SuperTack. A distância Z inferior do suporte passou de 0,16 para 0,24 mm na faixa de quase 113 mm sobre a borda interna. Mantivemos a distância Z superior de 0,16 mm, duas camadas de interface embaixo e três em cima. O suporte normal saiu com facilidade. A barra voltou livremente nos estabilizadores do CIDOO QK61 V2 com a geometria original dos três encaixes. Como o teste combinou ajustes de fatiamento, ele não isola a causa do travamento anterior.

Os oito projetos individuais e o conjunto de 61 teclas usam o perfil de altura variável acima, com uma linha por objeto compartilhado. As cópias públicas mantêm PLA genérico e PEI texturizado. No G-code do conjunto, as 61 peças apresentaram as 91 camadas previstas e a abertura de 1,40 mm nas amostras dos 71 encaixes. A primeira camada preservou as 218 linguetas. A verificação dos demais tamanhos com esse perfil foi feita no fatiador.

## Limites da simulação

Os [STEP de referência](../references/README.md) são modelos comunitários. O Open CASCADE triangula as peças com deflexão linear de 0,003 mm e angular de 0,075 rad. Algumas faces pequenas dos STEP não geram triângulos, e algumas malhas de referência têm bordas abertas. O teste mede as superfícies disponíveis. As malhas completas dos oito STLs YLO passaram nos testes de fechamento. A simulação não cobre todas as revisões de fabricante, flambagem da barra, força fora do centro, acessórios da placa ou deformações do plástico.

Os oito arquivos foram fatiados separadamente com Bambu Lab A1, bico de 0,4 mm, Bambu PLA Basic, perfil High Quality de 0,08 mm e suportes desligados. Cada peça gerou 87 camadas. A checagem do CodeSculpt sinalizou parede fina próxima à cruz. O fatiamento confirma que o software gerou trajetórias, mas o desempenho das pontes e a precisão das paredes dependem da impressora.
