# AI Marketing Assistant (MarketMind AI)

Turns raw retail transactions into a complete, reviewable marketing plan:
customer segments, product recommendations, 10 campaigns with AI-written copy,
ad images, target audience lists, and a Streamlit dashboard to explore it all.

## Dataset

The project uses the **Online Retail** dataset from the UCI Machine Learning Repository: https://archive.ics.uci.edu/dataset/352/online+retail

- Real transactions of a UK-based, non-store online retailer that mainly sells all-occasion gifts (many customers are wholesalers).
- Period: 01/12/2010 to 09/12/2011, 541,909 raw rows. After cleaning, about 392K transactions and 4,338 customers remain.
- Stored locally as `data/Online Retail.xlsx`.
- Source paper: Daqing Chen, Sai Laing Sain and Kun Guo (2012), *Journal of Database Marketing and Customer Strategy Management*, Vol. 19, No. 3.

## How it works

| Step | What decides | Where |
|------|--------------|-------|
| Clean data, compute RFM, segment customers (KMeans, 4 segments) | Python / scikit-learn | `src/data_cleaning.py`, `customer_analysis.py`, `customer_segmentation.py` |
| Rank products, filter marketable ones, recommend per segment | Python | `src/product_analysis.py`, `product_filtering.py`, `segment_product_recommendations.py` |
| Define the 10 campaigns (segment, concept, channel, mechanic, metric) | Rule-based | `src/campaign_blueprints.py` |
| Write subject, headline, body, CTA | Local LLM (Ollama) | `src/campaign_writer.py`, `campaign_batch.py` |
| Generate ad images | Replicate (Flux-schnell) | `src/media_generator.py`, `campaign_media_generator.py` |
| Build audience lists, simulate campaigns | Python | `src/lead_targeting.py`, `campaign_simulation.py` |
| Explore everything | Streamlit | `app.py` |

Design principle: Python decides **what** each campaign is and supplies verified statistics; the LLM only writes the creative text.
The plan makes no performance claims. Success metrics describe what to *measure*, and all AI-written text must be reviewed by a human before use.

## Segments

| Segment | Customers | Profile |
|---------|-----------|---------|
| High Value | 713 | Recent, frequent, highest spend |
| Loyal / Mid | 1,166 | Regular buyers, medium spend |
| Recent / Low | 837 | Recently active, few orders |
| Lost / At-risk | 1,622 | Last purchase about 6 months ago |

## Setup

```bash
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
```

Copy `.env.example` to `.env` in the project root (it is git-ignored) and fill in your token:

```
REPLICATE_API_TOKEN=your_token_here
```

For campaign copy you also need [Ollama](https://ollama.com) running locally (`http://localhost:11434`) with the model pulled:

```bash
ollama pull llama3.2:3b
```

## Run the pipeline

Run everything from the project root, in this order:

```bash
# 1. Data and segmentation
python src/data_cleaning.py
python src/customer_analysis.py
python src/customer_segmentation.py
python src/marketing_strategy.py

# 2. Products
python src/product_analysis.py
python src/product_filtering.py
python src/segment_product_recommendations.py

# 3. Campaigns (needs Ollama)
python src/campaign_blueprints.py        # validate the 10 blueprints
python src/campaign_batch.py             # optional: --model <name>
python src/lead_targeting.py
python src/campaign_simulation.py

# 4. Ad images (needs REPLICATE_API_TOKEN)
python -m src.campaign_media_batch

# 5. Dashboard
streamlit run app.py
```

Pre-generated results already exist in `outputs/`, so you can launch the dashboard directly without re-running the pipeline.

## Project structure

```
app.py                 Streamlit dashboard
data/                  Raw Online Retail dataset
models/                Saved KMeans segmentation model
outputs/               Generated CSVs, campaign plan (json/txt), images, audience lists
src/                   Pipeline scripts
tests/                 Replicate image-API smoke tests (python -m tests.test_media_generation)
```

## Known limitations

- Small local LLMs can produce repetitive or generic copy; `campaign_batch.py` regenerates texts that are too similar, but a human review is still required.

## License

MIT. See `LICENSE`. The Online Retail dataset belongs to its original authors (UCI Machine Learning Repository); please cite it if you reuse the data.
