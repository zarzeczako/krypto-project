
## 🔗 Kryptopol  

**Analyze how global events shape cryptocurrency markets.**  

Kryptopol is a web application that connects cryptocurrency price data with real-world events. It helps identify the impact of events — from global economy and politics to technology trends, social media buzz, and pop culture — on the prices of cryptocurrencies such as Bitcoin and Ethereum.  

The system lets you **import data, analyze event impact, and visualize trends** through an interactive dashboard.  

---

## 📌 Project Overview  

The goal of Kryptopol is to integrate and analyze how different types of events influence cryptocurrency value over time. The platform provides insights such as:  

- 📱 **How do social media events affect crypto markets?**  
- 💸 **Which event categories have the strongest impact on prices?**  
- 🔄 **Do different cryptocurrencies react the same way to the same event?**  

**Users can:**  
- Import events from **JSON** and **XML**  
- Import cryptocurrency datasets  
- Add **custom events** via the app  
- Go to the **analysis page**, select a cryptocurrency and an event, and generate a chart  
- See how the cryptocurrency behaved **20 days before and 20 days after the event**  

---

## 🛠️ Technologies  

- **Backend:** Python 3, Flask, Flask-SQLAlchemy  
- **Frontend:** HTML, CSS, JavaScript  
- **Database:** MySQL (with option to import/export SQLite)  
- **Data formats:** JSON, XML  
- **Libraries:** Pandas, PyMySQL  

---

## ⚙️ Setup Instructions  

### 1. Clone the repository  
```bash
git clone https://github.com/your-username/kryptopol.git
cd kryptopol
````

### 2. Create a virtual environment & install dependencies

```bash
python -m venv venv
venv\Scripts\activate   # Windows
# or
source venv/bin/activate   # Linux/Mac

pip install -r requirements.txt
```

### 3. Start MySQL

Make sure you have a running MySQL server (e.g. via XAMPP, Docker, or MySQL Installer).
Create a database, for example:

```sql
CREATE DATABASE kryptopol CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Update your connection string in `app/__init__.py` (or config file):

```python
app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+pymysql://root:yourpassword@localhost:3306/kryptopol"
```

### 4. Run the application

```bash
python run.py
```

The app will be available at http://localhost:5000/dashboard .

---

## 📂 Features

### 🔐 Authentication

* Register and log in with JWT tokens
* Access protected API routes

### 📊 Data Handling

* Import events from **JSON** and **XML**
* Import cryptocurrencies from **JSON** and **XML**
* Export events back to **JSON/XML** or download full database

### 📰 Events

* Browse all stored events
* Add your own events (category, title, date)

### 📈 Analysis

* Select a cryptocurrency and an event
* Generate a timeline chart showing the price **20 days before and 20 days after the event**
* Compare multiple cryptos against the same event

---

## 📡 Data Sources

* **Cryptocurrency prices:** [CoinGecko](https://www.coingecko.com/) API (JSON/XML)
* **Events:** Curated from industry articles and media reports (stored locally in JSON/XML)

---

## 🚀 Roadmap

* [ ] More advanced statistical analysis of event impact
* [ ] Machine learning models for event prediction
* [ ] Real-time event ingestion (news/social media APIs)

---

## 📜 License

MIT License – feel free to use and modify Kryptopol.


