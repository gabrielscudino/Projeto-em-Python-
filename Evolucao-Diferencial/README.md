<div align="center">

# Laboratório de Otimização Não Linear

**Otimização não linear aplicada à cinética química**

Engenharia Química · UFES · Grupo 2

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Aplicativo-FF4B4B?logo=streamlit&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-Computação-013243?logo=numpy&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-Visualização-3F4F75?logo=plotly&logoColor=white)

[Executar localmente](#execução-local) · [Hospedar no Streamlit](#publicação-no-streamlit-community-cloud) · [Resultados](#resultados-de-referência)

</div>

## Autoria do projeto acadêmico

**Grupo 2 — Engenharia Química, UFES Campus Alegre**  
Disciplina: Otimização Não Linear.

- Andresa Gonçalves Zape
- Gabriel Scudino Freitas
- Leticia Scaramussa Souza
- Weverton Gonçalves Ewald

Simulador interativo adaptado do notebook do grupo com auxílio do ChatGPT.

## Sobre o projeto

Simulador didático da estratégia **DE/rand/1/bin**, aplicado à estimação dos parâmetros cinéticos da saponificação do acetato de etila com NaOH. Utiliza os 34 pontos experimentais e a calibração incorporados ao notebook acadêmico do Grupo 2.

O aplicativo permite acompanhar cada operação do algoritmo manual sem utilizar derivadas. A população é atualizada imediatamente após cada seleção.

## Métodos disponíveis

Escolha **Evolução Diferencial** ou **Gradiente Conjugado** no menu lateral do aplicativo. O CG usa o SciPy e permite alternar entre o gradiente analítico do notebook original e o gradiente numérico (sem `jac`). Exibe as iteradas aceitas, o histórico de avaliações de J, o gradiente e o ajuste cinético, além de comparar os quatro pontos iniciais. As contagens de avaliações podem variar com a versão do SciPy e com o tipo de gradiente. O mapa de J e os diagnósticos visuais são calculados separadamente.

## Laboratório interativo

| Recurso | Descrição |
|---|---|
| Espaço de busca | Mapa de log₁₀ J, população e vetores de mutação |
| Avanço manual | Inicialização, mutação, cruzamento e seleção |
| Reprodução automática | Etapa, avaliação ou geração |
| Parâmetros ajustáveis | Semente, NP, F, CR e gerações |
| Convergência | Histórico do melhor J acumulado |
| Modelo cinético | Concentrações experimentais e previstas |
| Comparação | Cinco sementes e exportação de resultados CSV |

## Modelo matemático

Para o reator batelada isotérmico, com concentração inicial de 0,045 mol/L e temperatura de 19,1 °C:

$$\frac{dC_B}{dt}=-kC_B^n$$

$$C_B(t)=\left[C_0^{1-n}+(n-1)kt\right]^{1/(1-n)}$$

A função objetivo é a soma dos quadrados dos resíduos, expressos em mmol/L:

$$J(z)=\sum_{i=1}^{34}\left[1000(C_{B,i}^{exp}-C_B(t_i;k,n))\right]^2$$

O vetor de otimização é $z=(\ln k,n)$, com $10^{-4}\leq k\leq1$ e $1.05\leq n\leq3$.

## Como a Evolução Diferencial funciona

1. **Inicialização:** sorteia NP indivíduos e avalia J para cada um.
2. **Mutação:** seleciona três indivíduos distintos, diferentes do atual; calcula $v=x_a+F(x_b-x_c)$ e aplica os limites.
3. **Cruzamento:** combina o vetor mutante e o indivíduo atual; garante ao menos uma coordenada proveniente do mutante.
4. **Seleção:** aceita o candidato se seu J for menor ou igual ao do indivíduo atual.
5. **Parada:** completa o orçamento de avaliações.

| Configuração original | Valor |
|---|---:|
| População (NP) | 20 |
| Mutação (F) | 0,7 |
| Cruzamento (CR) | 0,9 |
| Gerações após inicialização | 149 |
| Avaliações | 20 × (149 + 1) = 3.000 |
| Sementes | 2026, 2027, 2028, 2029, 2030 |

Uma semente inicializa o gerador pseudoaleatório. Sementes diferentes permitem avaliar a sensibilidade do método aos sorteios.

## Resultados de referência

Os resultados abaixo foram reexecutados com a configuração original do simulador:

| Semente | k* | n* | J* | Avaliações |
|---:|---:|---:|---:|---:|
| 2026 | 0,05565023 | 1,9074698 | 88,969328888 | 3.000 |
| 2027 | 0,05565023 | 1,9074698 | 88,969328888 | 3.000 |
| 2028 | 0,05565023 | 1,9074698 | 88,969328888 | 3.000 |
| 2029 | 0,05565023 | 1,9074698 | 88,969328888 | 3.000 |
| 2030 | 0,05565023 | 1,9074698 | 88,969328888 | 3.000 |

A concordância fornece evidência de robustez numérica nas condições testadas, mas não é prova de mínimo global.

## Estrutura

```text
Evolucao-Diferencial/
├── app.py                  # Navegação entre os métodos
├── ed_page.py              # Interface de Evolução Diferencial
├── cg_page.py              # Interface do Gradiente Conjugado
├── cg_core.py              # SciPy CG e rastreamento
├── test_cg.py              # Testes numéricos do CG
├── ed_core.py              # Dados, modelo cinético e algoritmo
├── requirements.txt        # Dependências
├── .streamlit/config.toml  # Tema para execução local
├── test_ed.py               # Testes numéricos
└── README.md               # Documentação
```

## Execução local

Python 3.10 ou superior.

```bash
git clone https://github.com/gabrielscudino/Projeto-em-Python-.git
cd Projeto-em-Python-/Evolucao-Diferencial
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Abra http://localhost:8501.

Para verificar os resultados numéricos:

```bash
python test_ed.py
python test_cg.py
```

## Publicação no Streamlit Community Cloud

[![Streamlit Community Cloud](https://img.shields.io/badge/Abrir-Streamlit%20Community%20Cloud-FF4B4B?logo=streamlit&logoColor=white)](https://share.streamlit.io/)

1. Entre com sua conta e autorize o acesso ao GitHub.
2. Crie um novo aplicativo a partir de um repositório existente.
3. Selecione os campos:

| Campo | Valor |
|---|---|
| Repository | `gabrielscudino/Projeto-em-Python-` |
| Branch | `main` |
| Main file path | `Evolucao-Diferencial/app.py` |

4. Clique em **Deploy**. O endereço público será mostrado após a implantação.

O link acima abre o serviço de hospedagem, não um aplicativo já publicado. A configuração de tema na subpasta é utilizada ao executar localmente a partir dela; o tema do serviço de hospedagem pode depender da configuração na raiz do repositório.

## Notas técnicas

- A página ED usa a implementação manual de DE; a página CG usa scipy.optimize.minimize.
- As avaliações usadas para desenhar o mapa da função objetivo são diagnósticas e não entram no orçamento da otimização.
- O histórico é calculado antes de ser reproduzido na interface, permitindo navegar para trás e para frente.
- Alterar os parâmetros cria um novo experimento.
- A validação numérica não substitui um teste da interface implantada.

**Origem:** trabalho acadêmico de Otimização Não Linear, Grupo 2, e notebook `Trabalho_Final_Otimizacao_Grupo2.ipynb`, baseado em dados de Mejri et al. (2018).

