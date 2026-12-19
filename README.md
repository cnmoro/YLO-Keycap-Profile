# YLO Keycap Profile

**Keycaps de perfil baixo para Cherry MX · 60% ANSI · 61 teclas**

![As 61 teclas YLO em cinco fileiras, em uma renderização dos STLs](docs/YLO-ANSI60.jpg)

[Baixar o projeto em ZIP](https://github.com/cnmoro/YLO-Keycap-Profile/archive/refs/heads/main.zip) · [STLs individuais](stl/) · [Simulador 3D offline](https://github.com/cnmoro/YLO-Keycap-Profile/raw/refs/heads/main/docs/YLO.html) · [Validação](docs/VALIDACAO.md)

O **Y** sugere as três extremidades do contorno. **LO** vem de *low profile*. Os dois ombros traseiros e a frente arredondada envolvem uma concha contínua. A superfície central da tecla de 1U tem 12,3 mm de diâmetro útil, sem as arestas de um V sob o dedo. Por baixo, cada tubo se abre em uma transição circular até o teto, sem hastes radiais.

A inspiração para o contorno veio do [TRIFL de rutomoda](https://geekhack.org/index.php?topic=119460.0). A geometria do YLO é original. Todas as fileiras usam o mesmo perfil, sem legendas. A profundidade é de 18 mm, a altura máxima é de 7,06 mm e o centro fica a 5,62 mm da base. As teclas largas preservam as curvas das pontas e alongam o apoio central.

## Escolha as peças

A coluna de quantidade monta um teclado ANSI de 61 teclas com Enter horizontal, barra de espaço centralizada de 6.25U e passo de 19,05 mm.

| Arquivo STL | Quantidade | Uso | Largura | Distância entre estabilizadores |
|---|---:|---|---:|---:|
| [1U](stl/YLO-1U.stl) | 46 | Letras, números, Esc e pontuação | 18,00 mm | — |
| [1.25U](stl/YLO-1.25U.stl) | 7 | Modificadores inferiores | 22,76 mm | — |
| [1.5U](stl/YLO-1.5U.stl) | 2 | Tab e barra invertida | 27,53 mm | — |
| [1.75U](stl/YLO-1.75U.stl) | 1 | Caps Lock centralizado | 32,29 mm | — |
| [2U](stl/YLO-2U.stl) | 1 | Backspace | 37,05 mm | 23,80 mm |
| [2.25U](stl/YLO-2.25U.stl) | 2 | Enter e Shift esquerdo | 41,81 mm | 23,80 mm |
| [2.75U](stl/YLO-2.75U.stl) | 1 | Shift direito | 51,34 mm | 23,80 mm |
| [6.25U](stl/YLO-6.25U.stl) | 1 | Espaço | 118,01 mm | 100,00 mm |

## Confira o movimento

Abra [YLO.html](docs/YLO.html) localmente em um navegador com WebGL 2. Selecione a largura e clique em **Simular ciclo completo** para ver a montagem, os 4 mm de curso e o retorno. Arraste o controle para examinar uma posição. **Corte** revela os encaixes. **61 teclas** destaca todas as posições da largura selecionada.

O teste de colisão usa as malhas completas. O visor usa versões simplificadas e mostra os resultados calculados. A folga nominal mínima foi de **0,45 mm até a carcaça** e **1,05 mm entre teclas**. A distância menor, cerca de **0,026 mm**, fica na própria cruz de montagem. Consulte o [método e os limites](docs/VALIDACAO.md) antes de imprimir.

## Imprima uma amostra

Comece com uma peça de 1U. Para conferir os estabilizadores, imprima também uma de 2U antes do conjunto. As peças foram fatiadas e simuladas digitalmente. A retenção na cruz, o conforto e o retorno ainda precisam de testes físicos.

- Importe o STL em milímetros, a 100%, com a concha para cima e as bocas dos encaixes na mesa. A frente arredondada aponta para −Y.
- O teste usou PLA, bico de 0,4 mm, camada de 0,08 mm e suportes desligados. Veja o [resultado por peça](docs/slicing.csv). O consumo estimado para as 61 peças é de aproximadamente 88 g, antes de purgas e perdas adicionais.
- Veja a prévia da primeira camada. A parede perto das pontas da cruz chega a cerca de 0,51 mm. Se o fatiador deixar uma abertura, experimente o gerador de paredes Arachne.
- Confira as pontes internas, principalmente na barra de espaço. Elas devem cruzar o vão no sentido curto. Deixe a peça esfriar e encaixe sem forçar. Se necessário, ajuste a cavidade em `socket()` no gerador. Escalar a tecla inteira altera o espaçamento dos estabilizadores.

O encaixe foi desenhado para switches MX de altura convencional. A compatibilidade com Choc, MX Low Profile, stems com moldura e placas com LEDs salientes não foi testada.

## Reproduza os arquivos

O gerador usa Python 3.12, Manifold e [CodeSculpt 0.7.0](https://github.com/AmChuri/codesculpt/releases/tag/v0.7.0) nativo no PATH. Com [uv](https://github.com/astral-sh/uv) e o ambiente virtual ativado, rode os comandos a partir da raiz.

```sh
uv venv --python 3.12
# Windows PowerShell
.venv\Scripts\Activate.ps1
# Linux e macOS usam source .venv/bin/activate
uv pip install -r requirements.txt
python src/generate.py
python src/verify.py
python -m unittest discover -s tests -v
python src/bundle.py
```

Para uma largura específica, use `python src/generate.py 1.5`. O teste de movimento usa os arquivos STEP incluídos no projeto. O primeiro empacotamento baixa Three.js 0.180.0 e confere o SHA-256. Depois disso, o HTML funciona offline.

Para reproduzir o fatiamento com Bambu Studio instalado, rode `python src/slice_check.py`. A imagem de capa foi gerada com `blender -b --factory-startup -P src/render.py -- 2400` no Blender 5.2. Os arquivos temporários ficam em `build/`.

## Créditos

Os modelos STEP de terceiros vêm de [KiSwitch](references/README.md) sob licença MIT. O visualizador incorpora Three.js sob licença MIT. Os avisos de terceiros estão preservados nos arquivos correspondentes.
