# 📦 E-commerce Analytics Dashboard

Dashboard interativo construído com **Dash + Plotly** para análise exploratória de produtos de moda.

## Funcionalidades

| Gráfico | Descrição |
|---------|-----------|
| 📊 Histograma | Distribuição de preços com média e mediana |
| 🥧 Pizza | Participação de produtos por gênero |
| 🔵 Dispersão | Relação Nota × Número de Avaliações |
| 〰️ Densidade | Distribuição de descontos por gênero |
| 📦 Barras | Top 10 marcas por volume de produtos |
| 🔥 Mapa de Calor | Correlações entre variáveis numéricas |
| 📉 Regressão | Desconto × Preço com linha de tendência e R² |

### Filtros interativos
- Gênero (Masculino, Feminino, Infantil, Unissex)
- Temporada (Primavera/Verão, Outono/Inverno, Todas)
- Faixa de preço (slider)

Todos os gráficos atualizam simultaneamente ao aplicar filtros.

## Como executar

```bash
# 1. Clone o repositório
git clone https://github.com/seu-usuario/dash-ecommerce.git
cd dash-ecommerce

# 2. Instale as dependências
pip install -r requirements.txt

# 3. Execute a aplicação
python app.py
```

Acesse **http://localhost:8050** no navegador.

## Deploy no Render (gratuito)

1. Crie uma conta em [render.com](https://render.com)
2. New → Web Service → conecte o repositório GitHub
3. Preencha:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:server`
4. Clique em **Deploy**

> Adicione `gunicorn` ao `requirements.txt` para deploy.

## Estrutura

```
dash-ecommerce/
├── app.py                    # Aplicação principal
├── ecommerce_estatistica.csv # Dataset
├── requirements.txt          # Dependências
└── README.md
```

## Dataset

295 produtos de moda com: nota, número de avaliações, desconto, preço, marca, material, gênero e temporada.
