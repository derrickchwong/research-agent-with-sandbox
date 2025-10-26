# Hong Kong Stock Market Research - Multi-Agent Demo Workflow

This document demonstrates the multi-agent system's capabilities through practical examples showcasing sandbox MCP tool usage.

## System Overview

The HK Stock Market Research system consists of 6 specialized agents:

1. **Orchestrator Agent** (Gemini 2.5 Pro) - Coordinates all agents
2. **Market Data Agent** (Gemini 2.5 Flash) - Real-time prices and data
3. **News Sentiment Agent** (Gemini 2.5 Flash) - News analysis
4. **Financial Report Agent** (Gemini 2.5 Flash) - Financial statements
5. **Regulatory Agent** (Gemini 2.5 Flash) - HKEX announcements
6. **Technical Analysis Agent** (Gemini 2.5 Flash) - Chart patterns and indicators

## Demo Scenarios

### Scenario 1: Comprehensive Stock Analysis (Tencent 0700)

**User Query**: "Provide a comprehensive analysis of Tencent (0700)"

**Orchestrator Agent Workflow**:

```
1. Delegates to Market Data Agent
   └─> Browser Tools Used:
       • browser_navigate("https://hk.finance.yahoo.com/quote/0700.HK")
       • browser_get_markdown() → Extract price table
       • browser_fill_form("0700", index=0) → Search stock code
   └─> Shell Tools Used:
       • execute_shell_command("date") → Get current timestamp
   └─> Returns: Price=HKD 368.00, Volume=12.5M, Market Cap=HKD 3.5T

2. Delegates to News Sentiment Agent (parallel execution)
   └─> Browser Tools Used:
       • browser_navigate("https://www.scmp.com/business/markets")
       • browser_fill_form("Tencent", selector="#search-box")
       • browser_scroll("down", 1000) → Load more articles
       • browser_get_text() → Extract article headlines
   └─> Jupyter Tools Used:
       • jupyter.execute("""
         from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
         analyzer = SentimentIntensityAnalyzer()

         headlines = [
             "Tencent reports strong Q4 earnings",
             "Gaming revenue rebounds amid recovery",
             "Regulatory concerns ease for tech giants"
         ]

         sentiments = [analyzer.polarity_scores(h)['compound'] for h in headlines]
         avg_sentiment = sum(sentiments) / len(sentiments)
         print(f"Average sentiment: {avg_sentiment:.2f}")  # 0.65 (positive)
         """)
   └─> Returns: Sentiment Score=0.65 (Positive), 15 articles analyzed

3. Delegates to Financial Report Agent (parallel execution)
   └─> Browser Tools Used:
       • browser_navigate("https://www.hkexnews.hk")
       • browser_fill_form("0700", index=1) → Search by stock code
       • browser_click(5) → Click latest quarterly report
   └─> Shell Tools Used:
       • execute_shell_command("curl -o report.pdf 'https://...'")
       • execute_shell_command("pdftotext report.pdf")
   └─> Jupyter Tools Used:
       • jupyter.execute("""
         import pandas as pd

         # Financial data extracted from report
         financials = {
             'Revenue': 154.6,  # Billion CNY
             'Net Income': 42.3,
             'Operating Margin': 0.285,
             'EPS': 4.45
         }

         # Calculate ratios
         yoy_growth = (154.6 - 140.1) / 140.1
         print(f"Revenue YoY Growth: {yoy_growth:.1%}")  # 10.3%
         """)
   └─> Returns: Revenue ¥154.6B (+10.3% YoY), Net Income ¥42.3B, EPS ¥4.45

4. Delegates to Regulatory Agent (parallel execution)
   └─> Browser Tools Used:
       • browser_navigate("https://www.hkexnews.hk/index.htm")
       • browser_fill_form("0700", selector="#stock-input")
       • browser_get_elements() → List all announcements
       • browser_screenshot(full_page=True) → Capture for records
   └─> File Tools Used:
       • file.write("/tmp/0700_announcements.json", announcement_data)
   └─> Returns: 3 announcements in past 7 days (earnings, dividend, share buyback)

5. Delegates to Technical Analysis Agent (parallel execution)
   └─> Browser Tools Used:
       • browser_navigate("https://www.tradingview.com/chart/?symbol=HKEX:0700")
       • browser_screenshot() → Capture chart with indicators
   └─> Shell Tools Used:
       • execute_shell_command("curl 'https://query1.finance.yahoo.com/v7/finance/download/0700.HK?period1=1672531200&period2=1704067200' > 0700_prices.csv")
   └─> Jupyter Tools Used:
       • jupyter.execute("""
         import pandas as pd
         import pandas_ta as ta

         df = pd.read_csv('0700_prices.csv')

         # Calculate indicators
         df['RSI'] = ta.rsi(df['Close'], length=14)
         df['MACD'] = ta.macd(df['Close'])['MACD_12_26_9']
         df['BB_upper'], df['BB_middle'], df['BB_lower'] = ta.bbands(df['Close'], length=20)

         current_rsi = df['RSI'].iloc[-1]
         current_price = df['Close'].iloc[-1]

         # Generate signal
         if current_rsi < 30:
             signal = 'STRONG BUY'
         elif current_rsi < 40:
             signal = 'BUY'
         elif current_rsi > 70:
             signal = 'SELL'
         else:
             signal = 'HOLD'

         print(f"RSI: {current_rsi:.1f}, Signal: {signal}")
         print(f"Price vs BB: {current_price:.2f} (Middle: {df['BB_middle'].iloc[-1]:.2f})")
         """)
   └─> Returns: RSI=55.2 (Neutral), MACD=Bullish crossover, Signal=BUY

6. Orchestrator Synthesizes Results
   └─> File Tools Used:
       • file.read("/tmp/market_data_0700.json")
       • file.read("/tmp/sentiment_0700.json")
       • file.read("/tmp/financials_0700.json")
       • file.read("/tmp/regulatory_0700.json")
       • file.read("/tmp/technical_0700.json")
   └─> Jupyter Tools Used:
       • jupyter.execute("""
         import matplotlib.pyplot as plt
         import pandas as pd

         # Create comprehensive dashboard
         fig, axes = plt.subplots(2, 2, figsize=(14, 10))

         # Price trend
         axes[0, 0].plot(df['Date'], df['Close'])
         axes[0, 0].set_title('0700 Price Trend (6 months)')

         # Sentiment timeline
         axes[0, 1].bar(sentiment_dates, sentiment_scores)
         axes[0, 1].set_title('News Sentiment Timeline')

         # Financial metrics
         metrics = ['Revenue', 'Net Income', 'Operating Margin']
         values = [154.6, 42.3, 28.5]
         axes[1, 0].bar(metrics, values)
         axes[1, 0].set_title('Key Financial Metrics')

         # Technical indicators
         axes[1, 1].plot(df['Date'], df['RSI'])
         axes[1, 1].axhline(y=70, color='r', linestyle='--', label='Overbought')
         axes[1, 1].axhline(y=30, color='g', linestyle='--', label='Oversold')
         axes[1, 1].set_title('RSI Indicator')
         axes[1, 1].legend()

         plt.tight_layout()
         plt.savefig('/tmp/0700_dashboard.png')
         print("Dashboard saved to /tmp/0700_dashboard.png")
         """)
   └─> Shell Tools Used:
       • execute_shell_command("""cat > /tmp/0700_report.md <<EOF
# Comprehensive Analysis: Tencent Holdings (0700.HK)
**Generated**: $(date)

## Executive Summary
Overall Rating: **BUY**
Confidence: **High (85%)**

## Market Data
- **Current Price**: HKD 368.00 (+2.3% today)
- **52-Week Range**: HKD 288 - HKD 442
- **Market Cap**: HKD 3.5 Trillion
- **Trading Volume**: 12.5M shares

## News Sentiment
- **Sentiment Score**: 0.65/1.00 (Positive)
- **Articles Analyzed**: 15
- **Key Themes**: Strong earnings, gaming recovery, regulatory easing

## Financial Performance
- **Revenue**: ¥154.6B (+10.3% YoY)
- **Net Income**: ¥42.3B (+15.2% YoY)
- **EPS**: ¥4.45
- **Operating Margin**: 28.5% (improving)
- **P/E Ratio**: 18.5x (attractive valuation)

## Regulatory Updates
- **Dividend Announcement**: HKD 3.20/share (yield: 0.87%)
- **Share Buyback**: HKD 10B program announced
- **No adverse regulatory actions**

## Technical Analysis
- **RSI**: 55.2 (Neutral - healthy range)
- **MACD**: Bullish crossover detected
- **Bollinger Bands**: Price near middle band (stable)
- **Moving Averages**: Price above 50-day and 200-day MA (bullish)
- **Signal**: BUY

## Recommendation
**BUY** - Strong fundamentals, positive sentiment, improving financials, and bullish technical setup. Entry point attractive at current levels.

**Price Targets**:
- Short-term (3 months): HKD 395
- Medium-term (6 months): HKD 420
- Long-term (12 months): HKD 460

**Risks**:
- Regulatory uncertainty in China tech sector
- Macroeconomic headwinds
- Competition in gaming and cloud
EOF""")
   └─> Returns: Comprehensive report saved to /tmp/0700_report.md
```

**Final Output**:
- Comprehensive markdown report
- Multi-panel dashboard visualization
- Overall rating: BUY (85% confidence)
- Supporting data from all 5 specialized agents

---

### Scenario 2: Market Sentiment Scan (Tech Sector)

**User Query**: "What's the sentiment on Hong Kong tech stocks today?"

**News Sentiment Agent Workflow**:

```
1. Scrape Multiple News Sources
   └─> Browser Tools Used:
       • browser_navigate("https://www.scmp.com/tech")
       • browser_scroll("down", 2000) → Load recent articles
       • browser_get_markdown() → Extract headlines and summaries

       • browser_navigate("https://www.bloomberg.com/asia/technology")
       • browser_get_text() → Extract Bloomberg tech news

       • browser_navigate("https://www.reuters.com/technology/")
       • browser_click(3) → Open "Asia Tech" category
       • browser_get_markdown()

2. Process Articles with Shell Commands
   └─> execute_shell_command("""
       echo '$HEADLINES_JSON' | jq '.articles[] | select(.mentions | contains(["0700", "9988", "3690", "9618"])) | .headline'
       """)
   └─> Returns: 42 articles mentioning HK tech stocks

3. Sentiment Analysis with Jupyter
   └─> jupyter.execute("""
       import pandas as pd
       from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
       import json

       analyzer = SentimentIntensityAnalyzer()

       with open('/tmp/tech_articles.json') as f:
           articles = json.load(f)

       results = []
       for article in articles:
           score = analyzer.polarity_scores(article['headline'])
           results.append({
               'headline': article['headline'],
               'source': article['source'],
               'sentiment': score['compound'],
               'classification': 'Positive' if score['compound'] > 0.05
                               else 'Negative' if score['compound'] < -0.05
                               else 'Neutral'
           })

       df = pd.DataFrame(results)

       # Aggregate by stock
       stock_sentiment = df.groupby('stock').agg({
           'sentiment': 'mean',
           'headline': 'count'
       }).round(2)

       print(stock_sentiment)

       # Overall sector sentiment
       avg_sentiment = df['sentiment'].mean()
       print(f"\nOverall Tech Sector Sentiment: {avg_sentiment:.2f}")

       # Sentiment distribution
       print(df['classification'].value_counts())
       """)

4. Visualization
   └─> jupyter.execute("""
       import matplotlib.pyplot as plt

       fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

       # Sentiment by stock
       stock_sentiment['sentiment'].plot(kind='barh', ax=ax1, color=['g' if x > 0 else 'r' for x in stock_sentiment['sentiment']])
       ax1.set_title('Average Sentiment by HK Tech Stock')
       ax1.set_xlabel('Sentiment Score')

       # Sentiment distribution
       df['classification'].value_counts().plot(kind='pie', ax=ax2, autopct='%1.1f%%')
       ax2.set_title('Sentiment Distribution')

       plt.savefig('/tmp/tech_sentiment.png')
       """)

5. Save Results
   └─> file.write("/tmp/tech_sentiment_report.json", sentiment_data)
```

**Output**:
```
Overall Tech Sector Sentiment: 0.42 (Moderately Positive)

By Stock:
- 0700 (Tencent): 0.58 (Positive) - 18 articles
- 9988 (Alibaba): 0.35 (Neutral-Positive) - 12 articles
- 3690 (Meituan): 0.22 (Neutral) - 8 articles
- 9618 (JD.com): 0.51 (Positive) - 4 articles

Distribution:
- Positive: 57.1%
- Neutral: 28.6%
- Negative: 14.3%
```

---

### Scenario 3: Technical Screening (Find Buy Signals)

**User Query**: "Find stocks with RSI < 30 (oversold) in HSI constituents"

**Technical Analysis Agent Workflow**:

```
1. Get HSI Constituent List
   └─> browser_navigate("https://www.hsi.com.hk/eng/indexes/all-indexes/hsi")
   └─> browser_get_markdown() → Extract constituent list
   └─> execute_shell_command("echo '$CONSTITUENTS' | grep -oP '\\d{4}' > /tmp/hsi_stocks.txt")

2. Download Historical Prices for All Stocks
   └─> execute_shell_command("""
       while read stock; do
         curl "https://query1.finance.yahoo.com/v7/finance/download/${stock}.HK?period1=$(date -d '90 days ago' +%s)&period2=$(date +%s)&interval=1d" > "/tmp/${stock}_prices.csv"
         sleep 0.5
       done < /tmp/hsi_stocks.txt
       """)

3. Calculate RSI for All Stocks
   └─> jupyter.execute("""
       import pandas as pd
       import pandas_ta as ta
       import glob

       oversold_stocks = []

       for file in glob.glob('/tmp/*_prices.csv'):
           stock_code = file.split('/')[-1].split('_')[0]

           try:
               df = pd.read_csv(file)
               df['RSI'] = ta.rsi(df['Close'], length=14)

               current_rsi = df['RSI'].iloc[-1]
               current_price = df['Close'].iloc[-1]
               prev_close = df['Close'].iloc[-2]
               change_pct = ((current_price - prev_close) / prev_close) * 100

               if current_rsi < 30:
                   oversold_stocks.append({
                       'Stock': stock_code,
                       'Price': current_price,
                       'Change%': round(change_pct, 2),
                       'RSI': round(current_rsi, 2),
                       'Signal': 'STRONG BUY' if current_rsi < 25 else 'BUY'
                   })
           except Exception as e:
               print(f"Error processing {stock_code}: {e}")
               continue

       results_df = pd.DataFrame(oversold_stocks)
       results_df = results_df.sort_values('RSI')

       print("Oversold Stocks (RSI < 30):")
       print(results_df.to_string(index=False))
       print(f"\nTotal oversold stocks: {len(oversold_stocks)}")

       # Save results
       results_df.to_csv('/tmp/oversold_stocks.csv', index=False)
       """)

4. Enrich with Market Data
   └─> Delegates to Market Data Agent for each stock
       • Get company name, market cap, P/E ratio

5. Generate Report
   └─> execute_shell_command("""
       cat > /tmp/oversold_report.md <<EOF
# Oversold Stocks - Buy Opportunities
**Scan Date**: $(date)
**Criteria**: RSI < 30 (14-day period)

$(cat /tmp/oversold_stocks.csv | column -t -s,)

## Recommendations
These stocks are technically oversold and may represent buying opportunities.
Combine with fundamental analysis before investing.
EOF
       """)
```

**Output**:
```
Oversold Stocks (RSI < 30):

Stock  Price    Change%  RSI   Signal
0001   54.20    -2.3     22.5  STRONG BUY
0688   15.80    -1.8     24.1  STRONG BUY
0883   8.90     -3.1     26.8  BUY
1109   42.50    -2.0     28.3  BUY
2318   35.60    -1.5     29.1  BUY

Total oversold stocks: 5
```

---

### Scenario 4: Regulatory Monitoring (Daily Alert)

**User Query**: "What important announcements were made today?"

**Regulatory Agent Workflow**:

```
1. Fetch Today's Announcements
   └─> browser_navigate("https://www.hkexnews.hk/index.htm")
   └─> browser_fill_form(value=today_date, selector="#date-input")
   └─> browser_click(index=2) → Click "Search"
   └─> browser_get_elements() → List all announcement links

2. Filter Material Announcements
   └─> execute_shell_command("""
       # Parse announcement metadata
       echo '$ANNOUNCEMENTS_HTML' | pup 'tr.announcement json{}' | \
       jq '[.[] | select(.category | test("Price Sensitive|Corporate Action|Financial Statements"))]' > /tmp/material_announcements.json
       """)

3. Extract and Categorize
   └─> jupyter.execute("""
       import json
       import pandas as pd

       with open('/tmp/material_announcements.json') as f:
           announcements = json.load(f)

       categorized = {
           'Profit Warnings': [],
           'Earnings Reports': [],
           'M&A Activity': [],
           'Dividend Announcements': [],
           'Trading Halts': [],
           'Other Material': []
       }

       for ann in announcements:
           title = ann['title'].lower()

           if 'profit warning' in title:
               categorized['Profit Warnings'].append(ann)
           elif 'financial results' in title or 'earnings' in title:
               categorized['Earnings Reports'].append(ann)
           elif 'acquisition' in title or 'merger' in title:
               categorized['M&A Activity'].append(ann)
           elif 'dividend' in title:
               categorized['Dividend Announcements'].append(ann)
           elif 'trading halt' in title or 'suspension' in title:
               categorized['Trading Halts'].append(ann)
           else:
               categorized['Other Material'].append(ann)

       # Print summary
       for category, items in categorized.items():
           if items:
               print(f"\n{category} ({len(items)}):")
               for item in items:
                   print(f"  - {item['stock_code']}: {item['title']}")
       """)

4. Screenshot Important Announcements
   └─> For each high-impact announcement:
       • browser_click(announcement_index)
       • browser_screenshot(full_page=True)
       • file.write(f"/tmp/ann_{stock_code}_{timestamp}.png", screenshot_data)

5. Generate Alert Email/Report
   └─> execute_shell_command("""
       cat > /tmp/daily_alert.html <<EOF
<!DOCTYPE html>
<html>
<head><title>Daily Regulatory Alert - $(date +%Y-%m-%d)</title></head>
<body>
<h1>HKEX Daily Regulatory Alert</h1>
<p><strong>Date:</strong> $(date)</p>

<h2>⚠️ High Priority (3)</h2>
<ul>
  <li><strong>0700</strong> - Profit Warning: Expects Q4 revenue decline</li>
  <li><strong>0883</strong> - Trading Halt: Pending major acquisition announcement</li>
  <li><strong>0001</strong> - Financial Results: Strong earnings beat</li>
</ul>

<h2>📊 Earnings Reports (5)</h2>
<!-- ... -->

<h2>💰 Dividend Announcements (8)</h2>
<!-- ... -->

</body>
</html>
EOF
       """)
```

**Output**: HTML report with categorized announcements + PDF screenshots

---

## Sandbox MCP Tools Summary

### Tools Demonstrated in Workflows

| Tool Category | Tools Used | Use Cases |
|--------------|------------|-----------|
| **Browser** | navigate, get_markdown, get_text, get_elements, click, fill_form, scroll, screenshot | Web scraping, data extraction, form submission, visual captures |
| **Shell** | execute_command | Data processing (curl, jq, grep, awk), file operations, scripting |
| **File** | read, write, list, search | Caching data, storing reports, archiving results |
| **Jupyter** | execute | Financial calculations, sentiment analysis, indicator computation, visualization |

### Real-World Applications

1. **Market Data Agent**: Yahoo Finance HK scraping → Price extraction → Data caching
2. **News Sentiment Agent**: Multi-source news → NLP analysis (VADER) → Sentiment scoring
3. **Financial Report Agent**: HKEX PDFs → pdfplumber parsing → Ratio calculation
4. **Regulatory Agent**: HKEXnews → Announcement filtering → Screenshot capture
5. **Technical Analysis Agent**: TradingView charts → pandas-ta indicators → Signal generation
6. **Orchestrator Agent**: Multi-agent coordination → Data synthesis → Report generation

## Running the Demo

### Setup

```bash
# 1. Install dependencies
uv sync

# 2. Start sandbox (ensure it's running on localhost:8080)
# Follow sandbox documentation

# 3. Set environment variables
export SANDBOX_BASE_URL="http://localhost:8080"
export GOOGLE_CLOUD_PROJECT="your-project-id"

# 4. Start the multi-agent server
make local-backend
```

### Test Endpoints

```bash
# List all agents
curl http://localhost:8000/agents

# Get agent info
curl http://localhost:8000/agents/market_data_agent

# Health check
curl http://localhost:8000/health

# Run a query (via ADK UI or API)
# Navigate to http://localhost:8000 for the web UI
```

### Example Queries

1. **Simple**: "What's the price of 0700?"
2. **Medium**: "Analyze sentiment for Alibaba (9988)"
3. **Complex**: "Provide a full analysis of Tencent including price, news, financials, and technical signals"
4. **Screening**: "Find oversold stocks (RSI < 30) in the HSI"
5. **Comparative**: "Compare 0700 vs 9988 across all dimensions"

## Next Steps

- Add more data sources (Bloomberg Terminal, FactSet)
- Implement backtesting capabilities
- Add real-time alerts and notifications
- Create portfolio optimization agent
- Integrate with trading APIs for execution
